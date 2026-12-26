"""Fixtures for the r.stream.stats tests."""

import os

import pytest

import grass.script as gs
from grass.tools import Tools


@pytest.fixture(scope="module")
def stream_stats(tmp_path_factory):
    """Run r.stream.stats on a Strahler map from a synthetic DEM.

    The DEM slopes to the south with smoothed random noise, which gives
    a branching stream network. Returns the text output of the tool.
    """
    project = tmp_path_factory.mktemp("r_stream_stats") / "project"
    gs.create_project(project)
    with gs.setup.init(project, env=os.environ.copy()) as session:
        with Tools(session=session) as tools:
            tools.g_region(n=2000, s=0, e=2000, w=0, res=10)
            tools.r_mapcalc(expression="noise = row() + 20 * rand(0.0, 1.0)", seed=1)
            tools.r_neighbors(input="noise", output="elevation", size=7)
            tools.r_stream_extract(
                elevation="elevation",
                threshold=50,
                stream_raster="streams",
                direction="direction",
            )
            tools.r_stream_order(
                stream_rast="streams", direction="direction", strahler="strahler"
            )
            yield tools.r_stream_stats(
                stream_rast="strahler", direction="direction", elevation="elevation"
            ).text
