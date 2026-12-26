"""Tests for the r.stream.stats addon."""

import statistics

import pytest

COLUMNS = ["Bif.rt.", "Len.rt.", "Area.rt.", "Slo.rt.", "Grd.rt."]


def parse_output(text):
    """Return averaged ratios, their std devs, and the per-order ratio rows."""
    lines = text.splitlines()
    start = lines.index("Averaged stream ratios with standard deviations:")
    averages = [float(value) for value in lines[start + 2].split("|")]
    std_devs = [float(value) for value in lines[start + 3].split("|")]

    start = next(i for i, line in enumerate(lines) if line.startswith("Order | Bif"))
    rows = []
    for line in lines[start + 1 :]:
        if not line.strip():
            break
        rows.append([float(value) for value in line.split("|")])
    return averages, std_devs, rows


def test_network_has_enough_orders(stream_stats):
    """The test data needs at least order 3 for the ratio tests to be useful."""
    _, _, rows = parse_output(stream_stats)
    assert len(rows) >= 3


@pytest.mark.parametrize("column", COLUMNS)
def test_averaged_ratio_matches_per_order_ratios(stream_stats, column):
    """Averaged ratios and std devs match the ratios printed for each order.

    The area ratio is A(u) / A(u-1), so it is given for orders 2 to max.
    The other ratios compare order u with u+1, so they are given for
    orders 1 to max-1.
    """
    averages, std_devs, rows = parse_output(stream_stats)
    index = COLUMNS.index(column)
    orders = rows[1:] if column == "Area.rt." else rows[:-1]
    ratios = [row[index + 1] for row in orders]

    assert averages[index] == pytest.approx(statistics.mean(ratios), abs=1e-3)
    assert std_devs[index] == pytest.approx(statistics.stdev(ratios), abs=1e-3)
