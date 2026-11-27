"""Statistiques génériques. Chaque fonction renvoie aussi son dénominateur n."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.preparation_axes import MIN_GROUP_SIZE, split_multiselect


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalle de confiance à 95 % de Wilson pour une proportion k/n."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    margin = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (centre - margin, centre + margin)


def _with_intervals(counts: pd.Series, n: int) -> pd.DataFrame:
    table = pd.DataFrame({"effectif": counts.astype(int), "part": counts / n})
    bounds = [wilson_interval(int(k), n) for k in counts]
    table["ic95_bas"] = [b[0] for b in bounds]
    table["ic95_haut"] = [b[1] for b in bounds]
    return table


def multiselect_shares(
    data: pd.DataFrame, column: str, labels: dict[str, str] | None = None
) -> tuple[pd.DataFrame, int]:
    """Part des répondants à la question ayant coché chaque modalité."""
    answered = data[column].dropna()
    n = len(answered)
    counts = split_multiselect(answered).explode().value_counts()
    table = _with_intervals(counts, n)
    if labels:
        table = table.rename(index=lambda x: labels.get(x, x))
    return table, n


def single_choice_shares(
    data: pd.DataFrame,
    column: str,
    order: list[str] | None = None,
    labels: dict[str, str] | None = None,
) -> tuple[pd.DataFrame, int]:
    """Répartition d'une question à choix unique (somme = 100 %). Retourne (table, n)."""
    answered = data[column].dropna()
    n = len(answered)
    counts = answered.value_counts()
    if order:
        counts = counts.reindex(order, fill_value=0)
    table = _with_intervals(counts, n)
    if labels:
        table = table.rename(index=lambda x: labels.get(x, x))
    return table, n


def compare_zones(
    populations: dict[str, pd.DataFrame],
    column: str,
    labels: dict[str, str] | None = None,
    top: int | None = 10,
    sort_by: str | None = None,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Parts d'une question à choix multiples, une colonne par zone."""
    parts, sizes = {}, {}
    for zone, data in populations.items():
        table, n = multiselect_shares(data, column, labels)
        parts[zone], sizes[zone] = table["part"], n
    wide = pd.DataFrame(parts).fillna(0.0)
    sort_by = sort_by or list(populations)[-1]
    wide = wide.sort_values(sort_by, ascending=False)
    return (wide.head(top) if top else wide), sizes


def shares_by_group(
    data: pd.DataFrame,
    column: str,
    group: str,
    options: list[str],
    min_n: int = MIN_GROUP_SIZE,
) -> tuple[pd.DataFrame, pd.Series]:
    """Part de chaque option d'une question à choix multiples, par groupe."""
    d = data[data[column].notna()]
    lists = split_multiselect(d[column])
    flags = pd.DataFrame({o: lists.map(lambda items, o=o: o in items) for o in options}, index=d.index)
    grouped = flags.groupby(d[group], observed=True)
    table = grouped.mean()
    sizes = grouped.size().rename("n")
    table.loc[sizes < min_n, :] = np.nan
    return table, sizes


def rate_by_group(
    data: pd.DataFrame,
    flag: str,
    group: str,
    min_n: int = MIN_GROUP_SIZE,
) -> pd.DataFrame:
    """Taux d'un indicateur oui/non par groupe, avec intervalle de confiance."""
    d = data[data[flag].notna() & data[group].notna()]
    grouped = d.groupby(group, observed=True)[flag]
    table = pd.DataFrame({"n": grouped.size(), "effectif": grouped.sum().astype(int)})
    table["taux"] = table["effectif"] / table["n"]
    bounds = [wilson_interval(k, n) for k, n in zip(table["effectif"], table["n"])]
    table["ic95_bas"] = [b[0] for b in bounds]
    table["ic95_haut"] = [b[1] for b in bounds]
    table["masque"] = table["n"] < min_n
    return table


def distribution_by_group(
    data: pd.DataFrame,
    column: str,
    group: str,
    order: list[str] | None = None,
    labels: dict[str, str] | None = None,
    min_n: int = MIN_GROUP_SIZE,
) -> tuple[pd.DataFrame, pd.Series]:
    """Répartition d'une question à choix unique par groupe (chaque ligne = 100 %)."""
    d = data[data[column].notna() & data[group].notna()]
    table = pd.crosstab(d[group], d[column], normalize="index")
    if order:
        table = table.reindex(columns=order, fill_value=0.0)
    sizes = d.groupby(group, observed=True).size().rename("n")
    table = table.reindex(sizes.index)
    table.loc[sizes < min_n, :] = np.nan
    if labels:
        table = table.rename(columns=lambda x: labels.get(x, x))
    return table, sizes
