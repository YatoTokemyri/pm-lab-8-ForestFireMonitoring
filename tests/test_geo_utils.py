"""Тесты расчётных функций. Запуск: pytest (из корня репозитория)."""
import geopandas as gpd
import pytest
from shapely.geometry import Point, box

from geo_utils import (
    area_km2,
    count_per_district,
    nearest_distance,
    share_in_boundary,
    share_within,
    to_metric,
)

UTM_EKB = "EPSG:32641"  # зона UTM 41N, Екатеринбург


def layer(coords, crs=UTM_EKB):
    return gpd.GeoDataFrame(geometry=[Point(x, y) for x, y in coords], crs=crs)


def test_to_metric_converts_degrees_to_utm():
    ekb = layer([(60.6, 56.84)], crs="EPSG:4326")
    assert to_metric(ekb).crs.to_epsg() == 32641


def test_to_metric_requires_crs():
    with pytest.raises(ValueError):
        to_metric(gpd.GeoDataFrame(geometry=[Point(0, 0)]))


def test_nearest_distance_in_meters():
    sources = layer([(0, 0)])
    targets = layer([(300, 400)])  # 3-4-5: ровно 500 м
    assert nearest_distance(targets, sources).iloc[0] == pytest.approx(500)


def test_share_within_counts_border_as_inside():
    sources = layer([(0, 0)])
    targets = layer([(100, 0), (500, 0), (600, 0)])
    assert share_within(targets, sources, 500) == pytest.approx(2 / 3)


def test_share_within_rejects_degrees():
    sources = layer([(60.6, 56.84)], crs="EPSG:4326")
    targets = layer([(60.61, 56.84)], crs="EPSG:4326")
    with pytest.raises(ValueError, match="метрической"):
        share_within(targets, sources, 500)


def test_share_within_empty_targets():
    assert share_within(layer([]), layer([(0, 0)]), 500) == 0.0



UFA_UTM = "EPSG:32640"  # зона UTM 40N, Уфа


def polygons(geoms, crs=UFA_UTM):
    return gpd.GeoDataFrame(geometry=geoms, crs=crs)


def square(x0, y0, size=1000):
    return box(x0, y0, x0 + size, y0 + size)


def test_area_km2_of_one_square_kilometre():
    assert area_km2(polygons([square(0, 0)])) == pytest.approx(1.0)


def test_area_km2_of_empty_layer():
    assert area_km2(polygons([])) == 0.0


def test_share_in_boundary_ignores_points_outside():
    boundary = polygons([square(0, 0)])
    points = layer([(500, 500), (1500, 500)], crs=UFA_UTM)  # 1 точка из 2 внутри
    assert share_in_boundary(points, boundary) == pytest.approx(0.5)


def test_share_in_boundary_requires_crs():
    boundary = gpd.GeoDataFrame(geometry=[square(0, 0)])
    with pytest.raises(ValueError, match="CRS"):
        share_in_boundary(layer([(500, 500)], crs=UFA_UTM), boundary)


def test_count_per_district_splits_points_between_areas():
    districts = gpd.GeoDataFrame(
        {"name": ["А", "Б"]},
        geometry=[square(0, 0), square(1000, 0)],
        crs=UFA_UTM,
    )
    points = layer([(100, 100), (200, 200), (300, 300), (1100, 100)], crs=UFA_UTM)
    assert count_per_district(points, districts) == {"А": 3, "Б": 1}
