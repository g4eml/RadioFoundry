// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// DM-32UV debug link view keys (the `board` section, docs/spec/debuglink.md 3.7; key list in
// docs/spec/hardware-dm32.md 9): what a HIL test needs to see of the speaker path
#include "config.h"
#if CONFIG_DEBUGLINK	// the whole file
#include "dm32.h"
#include "debuglink/dl_fmt.h"

bool dm32_view_line(uint8_t i, char *buf, uint8_t len)
{
	switch (i) {
	case 0:		// who keeps the speaker amplifier on (dm32_amp_users): 0 while nothing plays
		dl_fmt(buf, len, "amp_users=0x%02x", (unsigned)dm32_amp_users());
		return true;
	case 1: {	// the AM gain loop (hardware-dm32.md 8.7): table index (41 = full gain, 0 = the bottom), dB taken off,
			// the 0x13 word it wants, 0x13 / 0x7E / 0x67 as read at the last status poll in AM, readings off 0x13
		dm32_radio_diag_t d;
		dm32_radio_diag(&d);
		if (!d.am) {
			dl_fmt(buf, len, "am_agc=off");
		} else {
			dl_fmt(buf, len, "am_agc=%u,%u,0x%03x,0x%04x,0x%04x,%u,%u", (unsigned)d.agc_idx, (unsigned)d.agc_db,
			       (unsigned)d.agc_word, (unsigned)d.am_r13, (unsigned)d.am_r7e, (unsigned)d.am_r67,
			       (unsigned)d.am_r7e_off);
		}
		return true;
	}
	default:
		return false;
	}
}

#endif
