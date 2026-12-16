"""TAXI AMIGÃO - Assistente de mobilidade urbana."""

import os
import math

import folium
import pandas as pd
import requests
import streamlit as st

from dotenv import load_dotenv
from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation

from services.maps_service import MapsService
from services.taxi_service import TaxiService
from services.route_service import RouteService

from database.history import (
    initialize_history,
    save_search,
    get_history
)


load_dotenv()

st.set_page_config(
    page_title="TAXI AMIGÃO",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="expanded"
)

USER_AGENT = os.getenv(
    "MAP_USER_AGENT",
    "TaxiAmigao/1.0 (contato: igor.clempch@gmail.com)"
).strip()


@st.cache_data(ttl=3600, show_spinner=False)
def geocode_address(address):
    """Pesquisa um endereço."""

    service = MapsService(USER_AGENT)
    return service.geocode(address)


@st.cache_data(ttl=600, show_spinner=False)
def search_taxis(latitude, longitude, radius):
    """Pesquisa táxis na região."""

    service = TaxiService()
    return service.search(latitude, longitude, radius)


@st.cache_data(ttl=300, show_spinner=False)
def calculate_route(origin_lat, origin_lon, dest_lat, dest_lon):
    """Calcula uma rota de automóvel."""

    service = RouteService()

    return service.calculate(
        {
            "latitude": origin_lat,
            "longitude": origin_lon
        },
        {
            "latitude": dest_lat,
            "longitude": dest_lon
        }
    )


def haversine(lat1, lon1, lat2, lon2):
    """Calcula distância geográfica em linha reta."""

    radius = 6371

    p1 = math.radians(lat1)
    p2 = math.radians(lat2)

    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)

    value = (
        math.sin(dp / 2) ** 2
        + math.cos(p1)
        * math.cos(p2)
        * math.sin(dl / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(value))


def render_map(origin, destination, taxis, route):
    """Renderiza o mapa da viagem."""

    map_object = folium.Map(
        location=[
            origin["latitude"],
            origin["longitude"]
        ],
        zoom_start=13,
        control_scale=True
    )

    folium.Marker(
        [
            origin["latitude"],
            origin["longitude"]
        ],
        popup="Sua localização",
        tooltip="Origem",
        icon=folium.Icon(
            color="green",
            icon="home"
        )
    ).add_to(map_object)

    folium.Marker(
        [
            destination["latitude"],
            destination["longitude"]
        ],
        popup=destination["address"],
        tooltip="Destino",
        icon=folium.Icon(
            color="red",
            icon="flag"
        )
    ).add_to(map_object)

    for taxi in taxis:
        folium.Marker(
            [
                taxi["latitude"],
                taxi["longitude"]
            ],
            popup=taxi["name"],
            tooltip=taxi["name"],
            icon=folium.Icon(
                color="blue",
                icon="taxi",
                prefix="fa"
            )
        ).add_to(map_object)

    if route:
        coordinates = [
            [lat, lon]
            for lon, lat in route["geometry"]
        ]

        folium.PolyLine(
            coordinates,
            color="#1565C0",
            weight=5,
            opacity=0.85,
            tooltip="Rota sugerida"
        ).add_to(map_object)

    return map_object


def show_taxis(taxis, origin):
    """Apresenta os táxis encontrados."""

    if not taxis:
        st.warning(
            "Nenhum ponto ou empresa de táxi foi encontrado "
            "nos dados cartográficos desta região."
        )
        return

    ranked = sorted(
        taxis,
        key=lambda taxi: haversine(
            origin["latitude"],
            origin["longitude"],
            taxi["latitude"],
            taxi["longitude"]
        )
    )

    st.subheader("🚕 Táxis encontrados")

    for taxi in ranked:
        distance = haversine(
            origin["latitude"],
            origin["longitude"],
            taxi["latitude"],
            taxi["longitude"]
        )

        with st.container(border=True):
            st.markdown(f"### 🚕 {taxi['name']}")

            st.write(
                f"**Distância em linha reta:** {distance:.2f} km"
            )

            if taxi["address"]:
                st.write(f"**Endereço:** {taxi['address']}")

            if taxi["phone"]:
                phone = "".join(
                    char for char in taxi["phone"]
                    if char.isdigit() or char == "+"
                )

                st.markdown(
                    f"📞 [Ligar para {taxi['phone']}]"
                    f"(tel:{phone})"
                )

            else:
                st.caption("Telefone não cadastrado no mapa.")

            if taxi["website"]:
                st.markdown(
                    f"[Acessar site da empresa]({taxi['website']})"
                )

            st.caption(
                "Fonte: OpenStreetMap. "
                "Distância calculada em linha reta; "
                "não representa tempo de chegada do táxi."
            )


def main():
    """Executa o TAXI AMIGÃO."""

    try:
        initialize_history()
    except Exception as error:
        st.error(f"Erro ao inicializar histórico: {error}")
        st.stop()

    st.markdown(
        """
        <style>
        .main-title {
            color: #1677D2;
            font-size: 42px;
            font-weight: 800;
        }
        .subtitle {
            color: #777;
            font-size: 17px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-title">🚕 TAXI AMIGÃO</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Seu parceiro de mobilidade urbana!'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    with st.sidebar:
        st.header("⚙️ Configurações")

        page = st.radio(
            "Navegação",
            [
                "Encontrar táxi",
                "Histórico de viagens",
                "Sobre o projeto"
            ]
        )

        st.divider()

        st.info(
            "Sua localização somente será consultada "
            "após sua autorização no navegador."
        )

    if page == "Sobre o projeto":
        st.subheader("Sobre o TAXI AMIGÃO")

        st.write(
            "Assistente de mobilidade urbana para "
            "pesquisar táxis, encontrar trajetos e "
            "consultar informações de viagem."
        )

        st.write("Tecnologias: Streamlit, Python, OpenStreetMap e OSRM.")
        return

    if page == "Histórico de viagens":
        st.subheader("📋 Histórico de viagens")

        try:
            history = get_history()

            if not history:
                st.info("Nenhuma viagem pesquisada.")
                return

            dataframe = pd.DataFrame([
                {
                    "Data": item.created_at,
                    "Origem": item.origin,
                    "Destino": item.destination,
                    "Distância (km)": item.distance_km,
                    "Tempo (min)": item.duration_minutes,
                    "Táxis encontrados": item.taxi_count
                }
                for item in history
            ])

            st.dataframe(
                dataframe,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "📥 Exportar CSV",
                dataframe.to_csv(index=False).encode("utf-8-sig"),
                "historico_taxi.csv",
                "text/csv"
            )

        except Exception as error:
            st.error(f"Erro no histórico: {error}")

        return

    st.subheader("📍 Onde você está?")

    use_gps = st.checkbox(
        "Autorizo o uso da minha localização atual"
    )

    origin = None

    if use_gps:
        try:
            location = streamlit_geolocation()

            if location and location.get("latitude") is not None:
                origin = {
                    "latitude": float(location["latitude"]),
                    "longitude": float(location["longitude"]),
                    "address": "Minha localização atual"
                }

                st.success("Localização GPS recebida.")

            else:
                st.info(
                    "Permita o acesso à localização no navegador "
                    "e aguarde a identificação do GPS."
                )

        except Exception as error:
            st.warning(f"Não foi possível acessar o GPS: {error}")

    st.markdown("### Ou informe sua região")

    origin_text = st.text_input(
        "Cidade, bairro ou endereço de origem",
        placeholder="Ex.: Centro, Guarulhos, SP"
    )

    destination_text = st.text_input(
        "Para onde você deseja ir?",
        placeholder="Ex.: Aeroporto de Guarulhos"
    )

    radius = st.slider(
        "Raio de pesquisa de táxis",
        min_value=500,
        max_value=15000,
        value=5000,
        step=500,
        format="%d metros"
    )

    search_button = st.button(
        "🚕 ENCONTRAR TÁXI E CALCULAR ROTA",
        type="primary",
        use_container_width=True
    )

    if search_button:

        if not destination_text.strip():
            st.error("Informe seu destino.")
            st.stop()

        with st.spinner("Localizando origem e destino..."):

            try:
                if origin is None:
                    if not origin_text.strip():
                        st.error(
                            "Autorize o GPS ou informe sua origem."
                        )
                        st.stop()

                    origin = geocode_address(origin_text)

                    if not origin:
                        st.error("Origem não encontrada.")
                        st.stop()

                destination = geocode_address(destination_text)

                if not destination:
                    st.error("Destino não encontrado.")
                    st.stop()

            except requests.RequestException as error:
                st.error(
                    f"Falha na consulta de localização: {error}"
                )
                st.stop()

            except Exception as error:
                st.error(f"Erro: {error}")
                st.stop()

        st.session_state.origin = origin
        st.session_state.destination = destination

        with st.spinner("Pesquisando táxis próximos..."):

            try:
                taxis = search_taxis(
                    origin["latitude"],
                    origin["longitude"],
                    radius
                )

            except Exception as error:
                st.error(
                    f"Não foi possível pesquisar táxis: {error}"
                )
                taxis = []

        with st.spinner("Calculando a melhor rota..."):

            try:
                route = calculate_route(
                    origin["latitude"],
                    origin["longitude"],
                    destination["latitude"],
                    destination["longitude"]
                )

            except Exception as error:
                st.warning(
                    f"Não foi possível calcular a rota: {error}"
                )
                route = None

        st.session_state.taxis = taxis
        st.session_state.route = route

        if route:
            try:
                save_search(
                    origin["address"],
                    destination["address"],
                    route["distance_km"],
                    route["duration_minutes"],
                    len(taxis)
                )
            except Exception as error:
                st.warning(
                    f"Consulta realizada, mas histórico não salvo: {error}"
                )

    if (
        "origin" in st.session_state
        and "destination" in st.session_state
    ):
        origin = st.session_state.origin
        destination = st.session_state.destination
        taxis = st.session_state.get("taxis", [])
        route = st.session_state.get("route")

        st.divider()
        st.subheader("🗺️ Resultado da sua viagem")

        col1, col2 = st.columns(2)

        with col1:
            st.caption("ORIGEM")
            st.write(origin["address"])

        with col2:
            st.caption("DESTINO")
            st.write(destination["address"])

        if route:
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Distância",
                f"{route['distance_km']} km"
            )

            col2.metric(
                "Tempo estimado",
                f"{route['duration_minutes']} min"
            )

            col3.metric(
                "Táxis encontrados",
                len(taxis)
            )

            st.caption(
                "Tempo calculado pelo serviço de rotas. "
                "Não inclui espera pelo táxi e pode variar "
                "conforme o trânsito."
            )

            if route["instructions"]:
                with st.expander("Ver instruções do trajeto"):
                    for instruction in route["instructions"]:
                        st.write(f"• {instruction}")

        st.subheader("📍 Mapa da viagem")

        map_object = render_map(
            origin,
            destination,
            taxis,
            route
        )

        st_folium(
            map_object,
            width=None,
            height=550,
            returned_objects=[]
        )

        show_taxis(taxis, origin)

        st.markdown(
            "[Abrir rota no Google Maps](https://www.google.com/maps/dir/"
            f"{origin['latitude']},{origin['longitude']}/"
            f"{destination['latitude']},{destination['longitude']}"
            "/data=!4m2!4m1!3e0)"
        )


main()