#ifndef _FUNCONFIG_H
#define _FUNCONFIG_H

// 24 MHz internal oscillator x 2 = 48 MHz (ch32fun's default, stated here
// because the baud rate depends on it).
#define FUNCONF_USE_HSI 1
#define FUNCONF_USE_PLL 1
#define FUNCONF_SYSTEM_CORE_CLOCK 48000000

// No printf: the test writes its own short lines to the UART, and nothing
// should wait for a debugger that isn't there.
#define FUNCONF_USE_DEBUGPRINTF 0
#define FUNCONF_USE_UARTPRINTF 0

#endif
