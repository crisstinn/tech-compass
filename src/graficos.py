"""Gráficos y tarjetas de la app."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import html

AZUL = "#0f8b8d"
NARANJA = "#f2a541"
VERDE = "#2a9d8f"
ROJO = "#e76f51"
ALTURA_MAPA = 720  # para que el mapa ocupe lo mismo que la comparación + tabla de la derecha
COLORES_GRUPOS = ["#08306b", "#4fb3bf", "#f2a541", "#e76f51"]
ESCALA = [[0, "#e0f3f8"], [0.5, "#4fb3bf"], [1, "#08306b"]]  # azul claro -> turquesa -> azul oscuro


def bandera(codigo2):
    """Imagen de la bandera a partir del código de 2 letras (Grecia es EL en Eurostat)."""
    codigo2 = "gr" if codigo2 == "EL" else codigo2.lower()
    return html.Img(src=f"https://flagcdn.com/24x18/{codigo2}.png", className="bandera")


# Textos que aparecen al pasar el ratón por cada línea del podio
AYUDA_DESTACA = ("Es el pilar en el que este país está más por encima de la media de los 27 países de la UE. "
                 "El número indica cuántos puntos (sobre 100) le saca a la media.")
AYUDA_FLOJEA = ("Es el pilar en el que este país está más por debajo de la media de la UE. "
                "El número indica cuántos puntos le faltan para llegar a la media.")
AYUDA_MENOS_FUERTE = ("Es su pilar con la nota más baja, pero aun así está por encima de la media de la UE. "
                      "Por eso no se considera una debilidad.")
AYUDA_SIGUIENTE = "Puntos de ventaja sobre el país que va justo detrás en el ranking."


def linea_ayuda(texto, clase, ayuda, clave):
    """Línea del podio que explica algo al pasar el ratón y, al hacer clic, lleva a la explicación."""
    return html.A(texto, href="#explicacion", title=ayuda + " (Haz clic para ver la explicación completa.)",
                  id={"tipo": "ayuda", "clave": clave}, className=f"{clase} ayuda")


def podio(resultado, nombres, codigos2, pilares):
    """Tres tarjetas con los tres primeros países."""
    medallas = ["🥇", "🥈", "🥉"]
    tarjetas = []
    for i in range(3):
        pais = resultado.index[i]
        fila = resultado.iloc[i]
        # Por qué se recomienda: en qué está más por encima y más por debajo de la media
        vs_media = (fila[pilares].astype(float) - resultado[pilares].mean()).dropna()
        if vs_media.empty:  # el usuario ha desmarcado todos los indicadores
            return []
        ventaja, desventaja = vs_media.idxmax(), vs_media.idxmin()
        diferencia = fila["nota"] - resultado.iloc[i + 1]["nota"]
        tarjetas.append(html.Div([
            html.Div([medallas[i], " ", bandera(codigos2[pais]), " ", nombres[pais]], className="podio-pais"),
            html.Div(f"{fila['nota']:.2f}", className="podio-nota"),
            linea_ayuda(f"✔ Destaca en {ventaja} ({vs_media[ventaja]:+.0f} vs. media)", "ventaja",
                        AYUDA_DESTACA, f"destaca-{i}"),
            # Si su peor pilar sigue por encima de la media, no "flojea": es su punto menos fuerte
            linea_ayuda(f"✘ Flojea en {desventaja} ({vs_media[desventaja]:+.0f} vs. media)", "desventaja",
                        AYUDA_FLOJEA, f"flojea-{i}")
            if vs_media[desventaja] < 0 else
            linea_ayuda(f"• Punto menos fuerte: {desventaja} ({vs_media[desventaja]:+.0f} vs. media)",
                        "descripcion", AYUDA_MENOS_FUERTE, f"menos-{i}"),
            linea_ayuda(f"+{diferencia:.2f} sobre el siguiente", "descripcion", AYUDA_SIGUIENTE, f"siguiente-{i}"),
        ], className="caja podio"))
    return tarjetas


def flecha(cambio):
    """▲3 si el país sube 3 puestos, ▼2 si baja 2, nada si se queda igual."""
    return f"  ▲{cambio}" if cambio > 0 else f"  ▼{-cambio}" if cambio < 0 else ""


def ranking(resultado, pais, puesto_base):
    """Barras ordenadas. puesto_base: puesto de cada país con pesos iguales (para las flechas)."""
    colores = [NARANJA if c == pais else AZUL for c in resultado.index]
    cambio = (puesto_base - resultado["puesto"]).reindex(resultado.index)
    textos = [f"{n:.1f}{flecha(c)}" for n, c in zip(resultado["nota"], cambio)]
    fig = px.bar(resultado.iloc[::-1], x="nota", y="nombre", orientation="h",
                 text=textos[::-1], height=500,
                 labels={"nota": "Nota (0-100)", "nombre": ""})
    fig.update_traces(marker_color=colores[::-1], textposition="outside", hovertemplate="%{y}: %{x:.2f}<extra></extra>")
    fig.update_layout(margin=dict(l=10, r=40, t=10, b=10), xaxis_range=[0, 100])
    fig.update_yaxes(dtick=1, tickfont_size=11)  # que se vean los 27 nombres
    return fig


def mapa(resultado, pais, columna):
    """Mapa coloreado por la columna elegida: nota global, un pilar o el grupo (clustering)."""
    df = resultado.reset_index()
    media, lider = df["nota"].mean(), df["nota"].max()
    df["dif_media"] = df["nota"] - media
    df["dif_lider"] = df["nota"] - lider

    # Frases que se leen solas en la ficha del mapa
    nombre_lider = df.loc[df["nota"].idxmax(), "nombre"]
    df["frase_media"] = [
        f"{abs(d):.2f} puntos {'por encima' if d >= 0 else 'por debajo'} de la media de la UE ({media:.2f})"
        for d in df["dif_media"]]
    df["frase_lider"] = [
        f"Es el 1º del ranking" if d == 0 else f"{abs(d):.2f} puntos menos que el 1º ({nombre_lider})"
        for d in df["dif_lider"]]

    if columna == "grupo":
        # Colores por grupo (categorías), con leyenda
        fig = px.choropleth(df.sort_values("grupo"), locations="pais", color="grupo",
                            color_discrete_sequence=COLORES_GRUPOS, hover_name="nombre",
                            hover_data={"pais": False, "nota": ":.2f", "puesto": True},
                            labels={"grupo": "Grupo"})
        fig.update_traces(marker_line_color="white", marker_line_width=0.6)
        fig.update_layout(legend=dict(orientation="h", y=-0.02, x=0, title=None))
        return _decorar_mapa(fig, df, pais, leyenda=True)

    fig = go.Figure(go.Choropleth(
        locations=df["pais"], z=df[columna], zmin=0, zmax=100, colorscale=ESCALA,
        marker_line_color="white", marker_line_width=0.6,
        colorbar=dict(title=columna if columna != "nota" else "Nota", thickness=12,
                      tickvals=[0, 25, 50, 75, 100],
                      ticktext=["0 bajo", "25", "50 medio", "75", "100 alto"]),
        customdata=df[["nombre", "nota", "puesto", "frase_media", "frase_lider"]],
        hovertemplate=("<b>%{customdata[0]}</b><br>"
                       "Nota global: %{customdata[1]:.2f} / 100<br>"
                       "Puesto: %{customdata[2]} de 27<br>"
                       "%{customdata[3]}<br>"
                       "%{customdata[4]}<extra></extra>"),
    ))
    return _decorar_mapa(fig, df, pais)


def _decorar_mapa(fig, df, pais, leyenda=False):
    """Borde naranja del país elegido, siglas de los países y estilo del fondo."""
    # País seleccionado: borde naranja grueso
    fig.add_trace(go.Choropleth(
        locations=[pais], z=[1], colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
        showscale=False, marker_line_color=NARANJA, marker_line_width=3, hoverinfo="skip"))
    # Siglas de los países encima del mapa
    fig.add_trace(go.Scattergeo(
        locations=df["pais"], text=df["pais"], mode="text", hoverinfo="skip",
        textfont=dict(size=9, color="#1b2a41")))

    fig.update_geos(fitbounds="locations", visible=False, bgcolor="#eaf2f8", projection_type="mercator",
                    showland=True, landcolor="#f7f9fb")
    fig.update_layout(height=ALTURA_MAPA, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="#eaf2f8",
                      showlegend=leyenda)
    fig.update_traces(showlegend=False, selector=dict(type="scattergeo"))
    return fig


def perfil(resultado, pais, nombre, pilares):
    """Diferencia del país con la media de la UE en cada pilar: verde = mejor, rojo = peor."""
    nota_pais = resultado.loc[pais, pilares].astype(float)
    media = resultado[pilares].mean()
    diferencia = nota_pais - media
    fig = go.Figure(go.Bar(
        x=pilares, y=diferencia, marker_color=[VERDE if d >= 0 else ROJO for d in diferencia],
        text=[f"{d:+.1f}" for d in diferencia], textposition="outside",
        customdata=list(zip(nota_pais, media)),
        hovertemplate=("<b>%{x}</b><br>" + nombre + ": %{customdata[0]:.2f}<br>"
                       "Media UE: %{customdata[1]:.2f}<br>Diferencia: %{y:+.2f}<extra></extra>"),
    ))
    fig.add_hline(y=0, line_color="#1b2a41", line_width=1)
    limite = max(10, abs(diferencia).max() * 1.3)
    fig.update_layout(height=420, yaxis_range=[-limite, limite],
                      yaxis_title=f"Puntos respecto a la media UE", margin=dict(t=20))
    return fig


def formato(valor, decimales):
    """Número en formato español: 4,7 · 0,192 · 63.970"""
    if pd.isna(valor):
        return "—"
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def decimales_de(columna):
    """Decimales según el tamaño de los números del indicador (iguales para el país y la media)."""
    tipico = columna.abs().median()
    return 0 if tipico >= 1000 else 1 if tipico >= 10 else 2 if tipico >= 0.5 else 3


def tabla_pais(datos, indicadores, pais, nombre):
    """Tabla con los datos reales del país frente a la media de la UE (verde = mejor, rojo = peor)."""
    filas = []
    for ind in indicadores.itertuples():
        valor, media = datos.loc[pais, ind.id], datos[ind.id].mean()
        d = decimales_de(datos[ind.id])
        mejor = (valor - media) * ind.sentido >= 0  # en costes, estar por debajo de la media es mejor
        filas.append(html.Tr([
            html.Td(ind.nombre),
            html.Td(formato(valor, d), className="ventaja" if mejor else "desventaja"),
            html.Td(formato(media, d)),
            html.Td(int(datos.loc[pais, "año_" + ind.id])),
        ]))
    cabecera = html.Tr([html.Th("Indicador"), html.Th(nombre), html.Th("Media UE"), html.Th("Año")])
    return html.Table([html.Thead(cabecera), html.Tbody(filas)], className="tabla")


def explicacion_podio(resultado, nombres, pilares):
    """Texto de "¿Qué significa esto?" con los números reales de los tres países del podio."""
    media = resultado[pilares].mean()
    parrafos = [html.P("Cada pilar tiene una nota de 0 (peor país de la UE) a 100 (mejor país). "
                       "Esto es lo que significa el podio con tus preferencias actuales:",
                       className="descripcion")]
    for i in range(3):
        pais, fila = resultado.index[i], resultado.iloc[i]
        vs_media = (fila[pilares].astype(float) - media).dropna()
        if vs_media.empty:
            return parrafos
        fuerte, debil = vs_media.idxmax(), vs_media.idxmin()
        nombre = nombres[pais]

        frases = [html.B(f"{nombre} ({i + 1}º, {fila['nota']:.2f} puntos). "),
                  f"Destaca en {fuerte}: saca {fila[fuerte]:.0f} en ese pilar, frente a una media de la UE "
                  f"de {media[fuerte]:.0f} ({vs_media[fuerte]:+.0f}). "]
        if vs_media[debil] < 0:
            frases.append(f"Flojea en {debil}: saca {fila[debil]:.0f}, por debajo de la media de "
                          f"{media[debil]:.0f} ({vs_media[debil]:+.0f}). ")
        else:
            frases.append(f"Su punto menos fuerte es {debil} ({fila[debil]:.0f}), pero aun así está por encima "
                          f"de la media de {media[debil]:.0f} ({vs_media[debil]:+.0f}), así que no es una debilidad. ")
        if i < 2:
            siguiente = resultado.index[i + 1]
            frases.append(f"Saca {fila['nota'] - resultado.iloc[i + 1]['nota']:.2f} puntos más que "
                          f"{nombres[siguiente]}, que va justo detrás.")
        parrafos.append(html.P(frases))
    return parrafos


def grafico_prediccion(resultado_pred, nombre_indicador, decimales):
    """Línea con los datos reales (continua), la tendencia (gris) y la predicción (naranja discontinua)."""
    serie, ajuste, pred = resultado_pred["serie"], resultado_pred["ajuste"], resultado_pred["prediccion"]
    # La predicción empieza en el último dato real para que la línea quede unida
    tramo = pd.concat([serie.tail(1), pred])
    formato_hover = f"%{{x}}: %{{y:,.{decimales}f}}"
    fig = go.Figure([
        go.Scatter(x=ajuste["año"], y=ajuste["valor"], mode="lines", name="Tendencia (regresión lineal)",
                   line=dict(color="#b8c2d0", width=2, dash="dot"), hoverinfo="skip"),
        go.Scatter(x=serie["año"], y=serie["valor"], mode="lines+markers", name="Datos reales",
                   line=dict(color=AZUL, width=3), marker=dict(size=8),
                   hovertemplate=formato_hover + "<extra>Dato real</extra>"),
        go.Scatter(x=tramo["año"], y=tramo["valor"], mode="lines+markers", name="Predicción",
                   line=dict(color=NARANJA, width=3, dash="dash"), marker=dict(size=9, symbol="diamond"),
                   hovertemplate=formato_hover + "<extra>Predicción</extra>"),
    ])
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=1.12),
                      yaxis_title=nombre_indicador, xaxis=dict(dtick=1), hovermode="x unified")
    return fig


def texto_prediccion(resultado_pred, nombre_pais, nombre_indicador, decimales):
    """Resumen en palabras de la predicción y de lo fiable que es la tendencia."""
    serie, pred = resultado_pred["serie"], resultado_pred["prediccion"]
    año_real, valor_real = int(serie["año"].iloc[-1]), serie["valor"].iloc[-1]
    año_pred, valor_pred = int(pred["año"].iloc[-1]), pred["valor"].iloc[-1]
    cambio = resultado_pred["cambio_anual"]
    r2 = resultado_pred["r2"]
    fiabilidad = "alta" if r2 >= 0.8 else "media" if r2 >= 0.5 else "baja"
    direccion = "sube" if cambio > 0 else "baja"
    return [
        html.P([f"{nombre_indicador} en {nombre_pais}: ",
                html.B(formato(valor_real, decimales)), f" en {año_real} → previsión de ",
                html.B(formato(valor_pred, decimales), className="naranja"), f" en {año_pred}."]),
        html.P(f"Desde {int(serie['año'].iloc[0])}, este indicador {direccion} de media "
               f"{formato(abs(cambio), decimales)} por año."),
        html.P([html.B(f"Fiabilidad de la tendencia: {fiabilidad} "), f"(R² = {formato(r2, 2)}). ",
                "El R² mide cuánto se ajusta la recta a los datos: 1 = perfecto, 0 = nada."],
               className="descripcion"),
        html.P("Es una tendencia basada en los años anteriores, no una certeza: cambios bruscos "
               "(crisis, nuevas leyes…) no se pueden prever.", className="descripcion"),
    ]
