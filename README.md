# Wibbly Wobbly IMU — Hardware
**When things get wobbly, the Wibbly Wobbly IMU tells you just how much they wibble or wobble!**

<img src="documents/images/product_photo.jpg" width="75%" alt="PCB size compared to 1 euro coin" />

6D IMU over CAN with 833Hz update rate and internal measurement for the signal delay.
The firmware can be found from: [wibblywobblyimu_firmware](https://github.com/samipukkila/wibblywobblyimu_firmware)

## Highlights
- [STM32F103](https://www.st.com/en/microcontrollers-microprocessors/stm32f1-series.html)
- [LSM6DSR IMU](https://www.st.com/en/mems-and-sensors/lsm6dsr.html)
- Under-voltage, reverse voltage, and over-current protection. Input voltage range up to 36V
- JST-PA connector with positive lock
- Accompanying "development fixture" with easily accessible breakout
- LED for maximal wobble action

## Repo layout

- `hardware/` — design files
  - `hardware/devfixture` development fixture
  - `hardware/wibblywobblyimu` what it says
- `scripts/` — Utility scripts (for example generator for JLCPCB manufacturing files)
- `ci_scripts/` — Scripts running in the CI
- `images/` — Dockerfiles for development

## TODO
- The SWD connector has a wrong part: the connector does not fit a standard cable
- The planned enclosure was [this](https://www.digikey.co.uk/en/products/detail/hammond-manufacturing/1551RFLBK/2094800) but the PCB doesn't fit too well...
- Is it worth to have a dedicated LDO for the IMU? (main concern being noise)
- Is it worth to have an LDO at all?
- Is it worth to have the SWD connector on the IMU at all if the development fixture is easy to use
- Would it be possible to arrange the development testpoints into an array for neatness
- If using the development fixture as it is, add an extra pogo to each corner so that the IMU sits better on it
- If possible, use larger diameter mounting screws for easier sourcing

## License

MIT — see [LICENSE](LICENSE).

<img src="documents/images/wibblywobblyimu_figure.png" width="15%" align="right" alt="Mainly useless cartoon figure of the wibbly wobbly IMU" />
