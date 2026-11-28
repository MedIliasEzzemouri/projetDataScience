import plotly.express as px


PALETTE = ["#38BDF8", "#818CF8", "#2DD4BF", "#F59E0B", "#64748B", "#F472B6"]

COULEURS_ZONES = {
    "France": "#38BDF8",
    "Europe": "#818CF8",
    "Monde": "#2DD4BF"
}

def graphique_repartition_confiance(table, titre, trier=True):
    """Affiche la répartition des réponses valides d'une question."""

    if trier:
        table = table.sort_values("Part")

    fig = px.bar(
        table,
        x="Part",
        y="Modalite",
        orientation="h",
        text="Part",
        hover_data=["Nombre"],
        title=titre,
        template="plotly_dark",
        color_discrete_sequence=[PALETTE[0]]
    )

    fig.update_traces(
        texttemplate="%{x:.1f} %",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Part des répondants (%)",
        yaxis_title="",
        xaxis_range=[0, max(table["Part"].max() * 1.25, 10)]
    )

    if not trier:
        fig.update_yaxes(
            categoryorder="array",
            categoryarray=list(table["Modalite"])[::-1]
        )

    return fig

    fig.update_layout(
        xaxis_title="Part des répondants (%)",
        yaxis_title="",
        xaxis_range=[0, max(table["Part"].max() * 1.25, 10)]
    )

    return fig


def graphique_zones_confiance(comparaison, titre):
    """Compare la répartition d'une question entre les zones."""

    fig = px.bar(
        comparaison,
        x="Part",
        y="Modalite",
        color="Zone",
        orientation="h",
        barmode="group",
        color_discrete_map=COULEURS_ZONES,
        hover_data=["Nombre", "N_valides"],
        title=titre,
        template="plotly_dark"
    )

    fig.update_layout(
        xaxis_title="Part des répondants (%)",
        yaxis_title="",
        legend_title="Zone"
    )

    return fig


def graphique_segments_confiance(table, titre):
    """Affiche la répartition d'une question selon un segment."""

    segment = table.index.name

    long = table.reset_index().melt(
        id_vars=segment,
        var_name="Modalite",
        value_name="Part"
    )

    fig = px.bar(
        long,
        x="Part",
        y=segment,
        color="Modalite",
        orientation="h",
        barmode="stack",
        title=titre,
        template="plotly_dark",
        color_discrete_sequence=PALETTE
    )

    fig.update_layout(
        xaxis_title="Part des répondants (%)",
        yaxis_title="",
        legend={"orientation": "h", "y": -0.3, "title": ""}
    )

    return fig