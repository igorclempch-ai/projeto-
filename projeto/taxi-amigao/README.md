
# TAXI AMIGÃO 🚕

Assistente inteligente de mobilidade urbana.

## Funcionalidades

- Localização GPS mediante autorização.
- Pesquisa de táxis próximos.
- Pesquisa por região.
- Cálculo de rota.
- Distância estimada.
- Tempo de viagem.
- Mapa interativo.
- Contatos cadastrados de empresas.
- Histórico de pesquisas.
- Exportação CSV.

## Tecnologias

- Python 3.12+
- Streamlit
- OpenStreetMap
- Nominatim
- Overpass API
- OSRM
- Folium
- SQLAlchemy
- Neon PostgreSQL

## Instalação

    pip install -r requirements.txt

## Configuração

Copie .env.example para .env.

Configure DATABASE_URL para utilizar Neon PostgreSQL.

Sem DATABASE_URL, a aplicação utiliza SQLite local.

Configure MAP_USER_AGENT com um identificador
de aplicação e contato válido.

## Execução

    streamlit run app.py

## Deploy

1. Publique o projeto no GitHub.
2. Conecte o repositório ao Render.
3. Utilize o arquivo render.yaml.
4. Configure DATABASE_URL.
5. Realize o deploy.

## Fontes cartográficas

OpenStreetMap:
https://www.openstreetmap.org/

Nominatim:
https://nominatim.org/

Overpass API:
https://overpass-api.de/

OSRM:
https://project-osrm.org/

## Observações

Os resultados de táxis dependem da existência de
cadastros nos dados do OpenStreetMap.

O tempo de rota é uma estimativa e não representa
necessariamente o trânsito em tempo real.

A aplicação não solicita nem reserva veículos.

O uso de serviços públicos deve respeitar seus
limites de requisição e políticas de utilização.

