export function forecastlabNav(current: string) {
  return [
    { href: "/forecastlab", label: "Overview" },
    { href: "/forecastlab/calibration", label: "Calibration" },
    { href: "/forecastlab/volatility", label: "Volatility" },
    { href: "/forecastlab/methodology", label: "Methodology" },
    { href: "/forecastlab/limitations", label: "Limitations" },
  ].map((item) => ({ ...item, current: item.href === current }));
}

export function exchangelensNav(current: string) {
  return [
    { href: "/exchangelens", label: "Summary" },
    { href: "/exchangelens/overview", label: "Overview" },
    { href: "/exchangelens/comparison", label: "Comparison" },
    { href: "/exchangelens/methodology", label: "Methodology" },
    { href: "/exchangelens/limitations", label: "Limitations" },
  ].map((item) => ({ ...item, current: item.href === current }));
}
