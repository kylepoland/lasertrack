// LaserTrack cartridge bring-up test, for the CH32V006F8U7 on cartridge PCB v1.
//
// Proves the connections, then gets replaced by the real firmware:
//   - blinks D1 (PC3) at 1 Hz
//   - once a second sends  HELLO id=<unique ID> up=<seconds> reset=<cause> rxerr=<n>
//   - answers               PING <text>  with  PONG <text>
// UART: USART1 remap 6, TX on PC5 (to the box), RX on PC6, 115200 8N1.
// Pin map: electronics/cartridge_pcb.md.
//
// PD1 (SWIO) is never touched, so the chip can always be reprogrammed.
// PD7 is left alone too: it is the reset pin by default, with its own pull-up.

#include "ch32fun.h"

#define PIN_LED   PC3
#define PIN_TX    PC5
#define PIN_RX    PC6
#define PIN_LEDA  PD2   // LED chain data lines: held low ("off") from the start
#define PIN_LEDB  PD3
#define BAUD      115200

// Received bytes go through a ring buffer filled by the interrupt, because
// sending a line blocks for a few ms and the UART only holds one byte.
#define RX_SIZE 256     // power of two
static volatile uint8_t  rx_buf[RX_SIZE];
static volatile uint16_t rx_head;
static volatile uint32_t rx_errors;   // overrun, noise or framing errors

void USART1_IRQHandler(void) __attribute__((interrupt));
void USART1_IRQHandler(void)
{
	uint32_t status = USART1->STATR;  // reading STATR then DATAR clears the flags
	uint8_t  byte   = USART1->DATAR;
	static uint16_t head;

	if (status & (USART_STATR_ORE | USART_STATR_NE | USART_STATR_FE)) rx_errors++;
	if (status & USART_STATR_RXNE) {
		rx_buf[head % RX_SIZE] = byte;
		rx_head = ++head;
	}
}

static void put_char(char c)
{
	while (!(USART1->STATR & USART_STATR_TXE));
	USART1->DATAR = c;
}

static void put_str(const char *s) { while (*s) put_char(*s++); }

static void put_hex32(uint32_t v)
{
	for (int shift = 28; shift >= 0; shift -= 4) put_char("0123456789abcdef"[(v >> shift) & 0xf]);
}

static void put_dec(uint32_t v)
{
	char digits[10];
	int n = 0;
	do { digits[n++] = '0' + v % 10; v /= 10; } while (v);
	while (n) put_char(digits[--n]);
}

static const char *reset_cause(uint32_t flags)
{
	// Power-on also sets the pin flag, so check power-on first.
	if (flags & RCC_PORRSTF)  return "power-on";
	if (flags & RCC_IWDGRSTF) return "watchdog";
	if (flags & RCC_WWDGRSTF) return "watchdog";
	if (flags & RCC_SFTRSTF)  return "software";
	if (flags & RCC_PINRSTF)  return "pin";
	return "other";
}

static void setup_pins(void)
{
	static const uint8_t unused[] = { PA1, PA2, PC0, PC1, PC2, PC4, PC7, PD0, PD4, PD5, PD6 };

	funGpioInitAll();
	funDigitalWrite(PIN_LEDA, FUN_LOW);
	funDigitalWrite(PIN_LEDB, FUN_LOW);
	funPinMode(PIN_LEDA, GPIO_CFGLR_OUT_10Mhz_PP);
	funPinMode(PIN_LEDB, GPIO_CFGLR_OUT_10Mhz_PP);
	funDigitalWrite(PIN_LED, FUN_LOW);
	funPinMode(PIN_LED, GPIO_CFGLR_OUT_10Mhz_PP);

	for (unsigned i = 0; i < sizeof(unused); i++) {   // pulled up, so they don't float
		funPinMode(unused[i], GPIO_CFGLR_IN_PUPD);
		funDigitalWrite(unused[i], FUN_HIGH);
	}
}

static void setup_uart(void)
{
	RCC->APB2PCENR |= RCC_APB2Periph_USART1 | RCC_APB2Periph_AFIO;
	// USART1 remap 6 (binary 0110): TX on PC5, RX on PC6
	AFIO->PCFR1 = (AFIO->PCFR1 & ~AFIO_PCFR1_USART1_RM) | AFIO_PCFR1_USART1_RM_1 | AFIO_PCFR1_USART1_RM_2;

	funPinMode(PIN_RX, GPIO_CFGLR_IN_PUPD);   // pull-up: idle while the Pi's TX is still off
	funDigitalWrite(PIN_RX, FUN_HIGH);

	USART1->BRR   = (FUNCONF_SYSTEM_CORE_CLOCK + BAUD / 2) / BAUD;
	USART1->CTLR2 = 0;
	USART1->CTLR3 = 0;
	USART1->CTLR1 = USART_CTLR1_TE | USART_CTLR1_RE | USART_CTLR1_RXNEIE | USART_CTLR1_UE;
	funPinMode(PIN_TX, GPIO_CFGLR_OUT_10Mhz_AF_PP);
	NVIC_EnableIRQ(USART1_IRQn);
}

static void handle_line(const char *line)
{
	static const char ping[] = "PING ";
	for (int i = 0; ping[i]; i++) if (line[i] != ping[i]) return;
	put_str("PONG ");
	put_str(line + 5);
	put_char('\n');
}

int main(void)
{
	SystemInit();
	setup_pins();

	uint32_t reset_flags = RCC->RSTSCKR;
	RCC->RSTSCKR |= RCC_RMVF;                 // clear them, so the next reset reports its own cause
	setup_uart();

	const uint32_t half_second = Ticks_from_Ms(500);
	uint32_t last = funSysTick32() - half_second;   // first HELLO straight away
	uint32_t halves = 0;
	uint16_t rx_tail = 0;
	char line[80];
	unsigned len = 0;

	while (1) {
		if ((uint32_t)(funSysTick32() - last) >= half_second) {
			last += half_second;
			funDigitalWrite(PIN_LED, (halves & 1) ? FUN_LOW : FUN_HIGH);
			if (!(halves & 1)) {
				put_str("HELLO id=");
				put_hex32(ESIG->UNIID1);
				put_hex32(ESIG->UNIID2);
				put_str(" up=");
				put_dec(halves / 2);
				put_str(" reset=");
				put_str(reset_cause(reset_flags));
				put_str(" rxerr=");
				put_dec(rx_errors);
				put_char('\n');
			}
			halves++;
		}

		while (rx_tail != rx_head) {
			char c = rx_buf[rx_tail++ % RX_SIZE];
			if (c == '\n') {
				line[len] = 0;
				handle_line(line);
				len = 0;
			} else if (c != '\r') {
				if (len < sizeof(line) - 1) line[len++] = c;
				else len = 0;             // too long to be ours: drop it
			}
		}
	}
}
