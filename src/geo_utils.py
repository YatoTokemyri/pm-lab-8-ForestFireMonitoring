"""Общие функции пространственных расчётов проекта.

Функции вынесены из ноутбуков, чтобы их можно было проверять автоматическими тестами
(tests/test_geo_utils.py) и использовать в нескольких ноутбуках одинаково.
В ноутбуке подключайте так:

    import sys; sys.path.append(str(BASE / "src"))   # в Colab BASE — папка на Диске с копией src/
    from geo_utils import to_metric, share_within
"""
from __future__ import annotations

import geopandas as gpd


def to_metric(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Возвращает слой в метрической проекции (зона UTM по центру слоя).

    Если слой уже в метрах, возвращает его без изменений.
    Если система координат не задана, выдаёт ошибку: угадывать её нельзя.
    """
    if gdf.crs is None:
        raise ValueError("У слоя не задана система координат (CRS)")
    if gdf.crs.is_projected:
        return gdf
    return gdf.to_crs(gdf.estimate_utm_crs())


def _require_metric(*layers: gpd.GeoDataFrame) -> None:
    for layer in layers:
        if layer.crs is None or not layer.crs.is_projected:
            raise ValueError("Расстояния считаются только в метрической проекции. Вызовите to_metric()")
    if len({layer.crs for layer in layers}) > 1:
        raise ValueError("Слои в разных системах координат. Приведите их к одной")


def nearest_distance(targets: gpd.GeoDataFrame, sources: gpd.GeoDataFrame) -> gpd.GeoSeries:
    """Расстояние в метрах от каждого объекта targets до ближайшего объекта sources."""
    _require_metric(targets, sources)
    if sources.empty:
        raise ValueError("Слой sources пуст: расстояние до ближайшего объекта не определено")
    joined = gpd.sjoin_nearest(targets[["geometry"]], sources[["geometry"]], how="left", distance_col="dist")
    return joined.groupby(level=0)["dist"].min().reindex(targets.index)


def share_within(targets: gpd.GeoDataFrame, sources: gpd.GeoDataFrame, distance_m: float) -> float:
    """Доля объектов targets, у которых ближайший объект sources не дальше distance_m метров."""
    if distance_m <= 0:
        raise ValueError("Расстояние должно быть положительным")
    if targets.empty:
        return 0.0
    dist = nearest_distance(targets, sources)
    return float((dist <= distance_m).mean())



def area_km2(gdf: gpd.GeoDataFrame) -> float:
    """Суммарная площадь полигонов слоя в квадратных километрах.

    Слой переводится в метрическую проекцию через to_metric(), поэтому
    площади не считаются в градусах. Пустой слой даёт 0.0.
    """
    if gdf.empty:
        return 0.0
    metric = to_metric(gdf)
    return float(metric.geometry.area.sum() / 1_000_000)


def share_in_boundary(targets: gpd.GeoDataFrame, boundary: gpd.GeoDataFrame) -> float:
    """Доля объектов targets, попавших внутрь границы boundary (от 0.0 до 1.0).

    Нужна, чтобы проверить, что очаги и камеры лежат в границах расчётной
    территории. Пустой слой targets даёт 0.0.
    """
    if targets.empty:
        return 0.0
    if boundary.empty:
        raise ValueError("Слой границы пуст: доля внутри границы не определена")
    if targets.crs is None or boundary.crs is None:
        raise ValueError("У слоёв не задана система координат (CRS)")
    border = to_metric(boundary)
    inside = targets.to_crs(border.crs).within(border.geometry.union_all())
    return float(inside.mean())


def count_per_district(points: gpd.GeoDataFrame, districts: gpd.GeoDataFrame,
                       name_col: str = "name") -> dict[str, int]:
    """Число точек в каждом районе: {название района: количество}."""
    if name_col not in districts.columns:
        raise ValueError(f"В слое районов нет поля {name_col}")
    if points.empty:
        return {str(name): 0 for name in districts[name_col]}
    borders = to_metric(districts)
    joined = gpd.sjoin(
        points.to_crs(borders.crs),
        borders[[name_col, "geometry"]],
        how="inner",
        predicate="within",
    )
    counts = joined[name_col].value_counts()
    return {str(name): int(counts.get(name, 0)) for name in borders[name_col]}
