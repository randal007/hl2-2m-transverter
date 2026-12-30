def enable_cl2(self, hz=116_000_000):
    """Put a clock on the HL2's CL2 connector (Versa5 clock chip)."""
    div = 1_305_600_000 / hz              # half of the 2611.2 MHz VCO
    n = int(div)
    frac = round((div - n) * 2**24)
    for reg, val in (
        (0x62, 0x3B),                     # 3.3 V CMOS output
        (0x2C, 0x00), (0x31, 0x81),       # use this output's own divider
        (0x3D, n >> 4), (0x3E, (n << 4) & 0xFF),
        (0x32, frac >> 22), (0x33, (frac >> 14) & 0xFF),
        (0x34, (frac >> 6) & 0xFF), (0x35, (frac & 0x3F) << 2),
        (0x63, 0x01),                     # output on
    ):
        self.write_versa5(reg, val)
