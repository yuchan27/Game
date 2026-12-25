"""v4 materials for weapons and icons. ids 15..30 (31 = hold-out). ramp dark -> light, outline colour, light response, vote weight."""
RUST, IRON, COPPER, EMBER, FROST, TEAL, ACID, OAK, CORD, VIOLET, GREENX, HERB, LEAD, CLOTH, GLASS, FLESH = range(15, 31)
RAMPX = {
    RUST: '1a0e0b 351b11 5a2d19 804022 a65a30 c98350', IRON: '12141a 22252d 393d47 585e6a 838a96 bcc3ca',
    COPPER: '2a120c 58261a 8e4428 c26e3e eaa468 ffd9a2', EMBER: '7a140e c22a16 f04a1c ff8c32 ffd27a',
    FROST: '1f4a8a 3a7fd0 66b4f4 c4ecff', TEAL: '0f6a66 1fb5a6 6ff5dd dcfff5', ACID: '2c4a10 55841a 94c62c dcf56a f6ffc0',
    OAK: '21140c 432c18 6c4a28 97703c c1985a dcbd84', CORD: '4a3c28 7e6a48 b39c6e ddcd9e', VIOLET: '1c0e36 3b1c6e 6a35ad a268e0 dcb4ff f6e8ff',
    GREENX: '0d3324 17613f 2f9c5e 74dc8c d4ffcf', HERB: '18241a 2f4430 56714c 8a9e72 bfcda4 e4ebcf', LEAD: '1b1d22 343840 565c66 7f8791 b0b7bd',
    CLOTH: '17140f 2e281d 4b4230 6d6046 93845f b8a981', GLASS: '16302c 2e5a50 58948a a0d4c6 eefff8', FLESH: '14070e 32101e 5e1c2e 8f3440 c25f5e e89a86'}
OUTX = {RUST: '140907', IRON: '0b0c11', COPPER: '1a0a07', EMBER: '3a0c08', FROST: '12264a', TEAL: '06272b', ACID: '14240a', OAK: '150b08', CORD: '241b10', VIOLET: '10081f',
        GREENX: '06190f', HERB: '0d150e', LEAD: '0e1014', CLOTH: '0f0c08', GLASS: '0a1a18', FLESH: '0b0408'}
#      ambient, diffuse, spec gain, spec power, sky reflection, vertical streak
LITX = {RUST: (.08, .54, .10, 8, .03, .04), IRON: (.08, .42, .30, 18, .10, .14), COPPER: (.10, .52, .32, 14, .10, .10), EMBER: (.22, .30, .05, 6, 0, 0), FROST: (.36, .30, .1, 8, 0, 0),
        TEAL: (.45, .45, .3, 8, 0, 0), ACID: (.30, .50, .55, 16, .06, .06), OAK: (.08, .56, .14, 12, 0, .06), CORD: (.20, .56, .1, 6, 0, 0), VIOLET: (.16, .56, .60, 16, .12, .06),
        GREENX: (.18, .56, .60, 16, .12, .06), HERB: (.18, .72, .08, 6, 0, 0), LEAD: (.14, .58, .42, 12, .06, .04), CLOTH: (.10, .72, .05, 6, 0, 0), GLASS: (.12, .44, .85, 22, .10, .22),
        FLESH: (.10, .60, .50, 16, .04, .04)}
WGTX = {RUST: 1.25, IRON: 1.25, COPPER: 1.35, EMBER: 2.0, FROST: 2.0, TEAL: 2.0, ACID: 1.6, OAK: 1.1, CORD: 1.7, VIOLET: 1.4, GREENX: 1.4, HERB: 1.1, LEAD: 1.2, CLOTH: .95, GLASS: 1.2, FLESH: 1.1}
