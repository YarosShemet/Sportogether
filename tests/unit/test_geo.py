import pytest

from sportogether.domain.geo import GeoPoint, haversine_km

WARSAW = GeoPoint(52.2297, 21.0122)
KRAKOW = GeoPoint(50.0647, 19.9450)


@pytest.mark.parametrize(
    ("a", "b", "expected_km"),
    [
        pytest.param(WARSAW, WARSAW, 0.0, id="same-point"),
        pytest.param(WARSAW, KRAKOW, 252.0, id="warsaw-krakow"),
        pytest.param(GeoPoint(0, 0), GeoPoint(0, 1), 111.2, id="one-degree-on-equator"),
    ],
)
def test_haversine_km(a: GeoPoint, b: GeoPoint, expected_km: float) -> None:
    assert haversine_km(a, b) == pytest.approx(expected_km, abs=1.0)


def test_haversine_is_symmetric() -> None:
    assert haversine_km(WARSAW, KRAKOW) == pytest.approx(haversine_km(KRAKOW, WARSAW))
