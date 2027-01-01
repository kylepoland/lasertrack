// Declarations only; see string.h in this folder. ch32fun.c provides these.
#pragma once
#include <stdarg.h>
#include <stddef.h>

int printf(const char *format, ...);
int vprintf(const char *format, va_list args);
int sprintf(char *buffer, const char *format, ...);
int snprintf(char *buffer, unsigned int size, const char *format, ...);
int puts(const char *s);
int putchar(int c);
