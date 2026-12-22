/*
 * rgb-cycle: show red, green and blue on the WS2812 RGB LED of the
 * Waveshare ESP32-S31-Zero, one color per second.
 *
 *   rgb-cycle [CYCLES]    CYCLES rounds of three colors; 0 or none: forever
 *
 * The LED is a multicolor LED of the kernel: multi_intensity takes the
 * red, green and blue values (0 to 255), brightness scales them.
 * Ctrl-C turns the LED off before the program ends.
 *
 * Build on the board: tcc -o rgb-cycle rgb-cycle.c
 */
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

#define LED "/sys/class/leds/rgb:status/"

static volatile sig_atomic_t stop;

static void on_signal(int sig)
{
	(void)sig;
	stop = 1;
}

/* Write one line to a file of the LED; return 0 on success. */
static int led_write(const char *file, const char *text)
{
	char path[128];
	FILE *f;
	int ok;

	snprintf(path, sizeof(path), LED "%s", file);
	f = fopen(path, "w");
	if (!f) {
		perror(path);
		return -1;
	}
	ok = fprintf(f, "%s\n", text) > 0;
	if (fclose(f) != 0)
		ok = 0;
	if (!ok) {
		perror(path);
		return -1;
	}
	return 0;
}

static int led_color(int r, int g, int b)
{
	char rgb[32];

	snprintf(rgb, sizeof(rgb), "%d %d %d", r, g, b);
	if (led_write("multi_intensity", rgb))
		return -1;
	return led_write("brightness", "255");
}

int main(int argc, char **argv)
{
	static const struct { const char *name; int r, g, b; } colors[] = {
		{ "red",   255, 0,   0   },
		{ "green", 0,   255, 0   },
		{ "blue",  0,   0,   255 },
	};
	int cycles = argc > 1 ? atoi(argv[1]) : 0;
	int round, i;

	signal(SIGINT, on_signal);
	signal(SIGTERM, on_signal);

	/* Without this, a trigger such as heartbeat would also drive the LED. */
	led_write("trigger", "none");

	for (round = 0; !stop && (cycles <= 0 || round < cycles); round++) {
		for (i = 0; i < 3 && !stop; i++) {
			if (led_color(colors[i].r, colors[i].g, colors[i].b))
				return 1;
			printf("%s\n", colors[i].name);
			fflush(stdout);
			sleep(1);	/* a signal ends the sleep early */
		}
	}

	led_write("brightness", "0");
	return 0;
}
