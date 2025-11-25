import streamlit as st
import pandas as pd
import plotly.express as px
import os
import base64
from io import BytesIO
from PIL import Image

logo_path = r"C:\Users\Hiba\Desktop\S8\techniques de veille\streaming\streaming\img.png"  # Utilisation de raw string

# Configuration de la page (doit être la première commande Streamlit)
st.set_page_config(
    page_title="VizStream",
    page_icon=logo_path if os.path.exists(logo_path) else "📊",  # Utilise le logo comme favicon si disponible
    layout="wide"
)


# Style CSS personnalisé avec espacements réduits
st.markdown("""
    <style>
    .header-container {
        display: flex;
        align-items: center;
        gap: 5px;
        margin-bottom: 0.5rem;
    }
    .header-container img {
        margin-bottom: 0;
        margin-right: 5px;
    }
    .header-container h1 {
        margin: 0;
        padding: 0;
        line-height: 1;
    }
    .sidebar-header {
        display: flex;
        align-items: center;
        gap: 5px;
        margin-bottom: 0.5rem;
    }
    .sidebar-header img {
        margin-right: 5px;
    }
    .stMultiSelect [data-baseweb=tag] {
        margin-right: 5px;
        margin-bottom: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# Chemin du logo
logo_path = r"C:\Users\Hiba\Desktop\S8\techniques de veille\streaming\streaming\img.png"

# Fonction pour convertir l'image en base64
def image_to_base64(img):
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()

# En-tête principal avec logo et titre rapprochés
try:
    logo = Image.open(logo_path)
    logo_base64 = image_to_base64(logo)
    st.markdown(
        f"""
        <div class="header-container">
            <img src="data:image/png;base64,{logo_base64}" width="50">
            <h1>VizStream</h1>
        </div>
        """,
        unsafe_allow_html=True
    )
except Exception as e:
    st.markdown("# VizStream", unsafe_allow_html=True)
    logo = None
    st.warning(f"Logo non chargé: {str(e)}")

# Chemins absolus des fichiers de données
data_files = {
    "fusion_Game": r"C:\Users\Hiba\Desktop\S8\techniques de veille\streaming\streaming\fusion_Game.xlsx",
    "fusion_live": r"C:\Users\Hiba\Desktop\S8\techniques de veille\streaming\streaming\fusion_live.xlsx",
    "fusion_nb_abonnees": r"C:\Users\Hiba\Desktop\S8\techniques de veille\streaming\streaming\fusion_nb_Abonnées.xlsx",
    "fusion_languages": r"C:\Users\Hiba\Desktop\S8\techniques de veille\streaming\streaming\Most_Popular_Streaming_Platforms_Languages.xlsx"
}

# Vérification de l'existence des fichiers
for file_name, file_path in data_files.items():
    if not os.path.exists(file_path):
        st.error(f"Le fichier {file_name} n'a pas été trouvé à l'emplacement {file_path}")
        st.stop()

# Chargement des données
@st.cache_data
def load_data():
    fusion_game = pd.read_excel(data_files["fusion_Game"])
    fusion_live = pd.read_excel(data_files["fusion_live"])
    fusion_nb_abonnees = pd.read_excel(data_files["fusion_nb_abonnees"])
    fusion_languages = pd.read_excel(data_files["fusion_languages"])
    
    # Nettoyage des données de langues
    fusion_languages['Pourcentage'] = fusion_languages['Pourcentage'].str.replace('%', '').astype(float)
    
    return fusion_game, fusion_live, fusion_nb_abonnees, fusion_languages

fusion_game, fusion_live, fusion_nb_abonnees, fusion_languages = load_data()

# Nettoyage des autres données
fusion_nb_abonnees = fusion_nb_abonnees.dropna(subset=['Nom du chaine', 'Abonnées'])
fusion_live = fusion_live.dropna(subset=['Nom du chaine', 'Téléspectateurs en direct'])
fusion_game = fusion_game.dropna()

# Filtre principal de plateforme - Multi-sélection
all_platforms = sorted(list(fusion_live['plateforme'].unique()))
selected_platforms = st.multiselect(
    "Choisissez une ou plusieurs plateformes", 
    options=['Toutes'] + all_platforms,
    default=['Toutes']
)

# Gérer la sélection
if 'Toutes' in selected_platforms or len(selected_platforms) == 0:
    platforms_to_show = all_platforms
else:
    platforms_to_show = selected_platforms

# Filtres dans la sidebar
with st.sidebar:
    if logo:
        st.markdown(
            f"""
            <div class="sidebar-header">
                <img src="data:image/png;base64,{logo_base64}" width="30">
                <h2>Filtres VizStream</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.header("Filtres VizStream")
    
    # Filtre par métrique pour les jeux
    metrics = {
        'Heures regardées': 'Heures regardées',
        'Spectateurs max': 'Spectateurs max',
        'Spectateurs moyens': 'Spectateurs moyens',
        'Channels (Pic)': 'Peak Channels',
        'Channels (Moyenne)': 'Avg Channels',
        'Viewers par Channel': 'Viewers/Channel'
    }
    selected_metric = st.selectbox(
        'Métrique à analyser', 
        list(metrics.keys()),
        index=0
    )
    
    # Nombre de jeux à afficher
    top_n_games = st.slider(
        'Nombre de jeux à afficher', 
        min_value=5, 
        max_value=50, 
        value=15
    )
    
    st.header("Filtres pour les chaînes")
    top_n_channels = st.slider(
        'Nombre de chaînes à afficher', 
        min_value=5, 
        max_value=50, 
        value=5
    )

# Section 1: Analyse des jeux
st.header("Analyse des Jeux par Plateforme")

# Filtrer les données de jeux selon les plateformes sélectionnées
filtered_game_df = fusion_game[fusion_game['plateforme'].isin(platforms_to_show)]

# Trier par la métrique sélectionnée
sorted_game_df = filtered_game_df.sort_values(by=metrics[selected_metric], ascending=False).head(top_n_games)

# Création du graphique des jeux (sans échelle logarithmique)
fig_games = px.bar(
    sorted_game_df,
    x='Nom du jeu',
    y=metrics[selected_metric],
    color='plateforme',
    title=f'Top {top_n_games} jeux par {selected_metric.lower()}',
    labels={'Nom du jeu': 'Jeu', metrics[selected_metric]: selected_metric}
)

# Personnalisation du graphique des jeux
fig_games.update_layout(
    xaxis={'categoryorder':'total descending'},
    hovermode='x unified',
    height=500
)

# Affichage du graphique des jeux
st.plotly_chart(fig_games, use_container_width=True)

# Section 2: Analyse des chaînes
st.header("Analyse des Chaînes")

# Filtrer les données selon les plateformes sélectionnées
fusion_live_filtered = fusion_live[fusion_live['plateforme'].isin(platforms_to_show)]
fusion_nb_abonnees_filtered = fusion_nb_abonnees[fusion_nb_abonnees['plateforme'].isin(platforms_to_show)]

# Colonnes pour les graphiques des chaînes
col1, col2 = st.columns(2)

with col1:
    # Trier par nombre de téléspectateurs en direct
    top_channels_live = fusion_live_filtered.sort_values(by='Téléspectateurs en direct', ascending=False).head(top_n_channels)
    
    fig_live = px.bar(
        top_channels_live, 
        y='Nom du chaine', 
        x='Téléspectateurs en direct', 
        orientation='h',
        title=f"Top {top_n_channels} chaînes en direct",
        labels={'Nom du chaine': 'Chaîne', 'Téléspectateurs en direct': 'Téléspectateurs'}
    )
    fig_live.update_layout(height=400, yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_live, use_container_width=True)

with col2:
    # Trier par nombre d'abonnés
    top_channels_abonnees = fusion_nb_abonnees_filtered.sort_values(by='Abonnées', ascending=False).head(top_n_channels)
    
    fig_abonnees = px.bar(
        top_channels_abonnees, 
        y='Nom du chaine', 
        x='Abonnées', 
        orientation='h',
        title=f"Top {top_n_channels} chaînes par abonnés",
        labels={'Nom du chaine': 'Chaîne', 'Abonnées': 'Abonnés'}
    )
    fig_abonnees.update_layout(height=400, yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_abonnees, use_container_width=True)

# Section 3: Analyse des langues
st.header("Analyse des Langues par Plateforme")

# Palette de couleurs améliorée
language_colors = px.colors.qualitative.Vivid

# Préparation des données
fusion_languages_filtered = fusion_languages[fusion_languages['Plateforme'].isin(platforms_to_show)]

def prepare_language_data(df):
    result = []
    for platform in df['Plateforme'].unique():
        platform_data = df[df['Plateforme'] == platform]
        top_languages = platform_data.nlargest(3, 'Pourcentage')
        other_percent = 100 - top_languages['Pourcentage'].sum()
        
        if other_percent > 0:
            other_row = {
                'Plateforme': platform,
                'Heures Regardées': platform_data['Heures Regardées'].iloc[0],
                'Langue': 'Autres langues',
                'Pourcentage': other_percent
            }
            result.append(pd.concat([top_languages, pd.DataFrame([other_row])]))
        else:
            result.append(top_languages)
    return pd.concat(result)

language_data = prepare_language_data(fusion_languages_filtered)

# Visualisation adaptative
if len(platforms_to_show) == 1:
    # Camembert pour une seule plateforme
    platform = platforms_to_show[0]
    platform_data = language_data[language_data['Plateforme'] == platform]
    
    fig = px.pie(
        platform_data,
        values='Pourcentage',
        names='Langue',
        title=f"Répartition des langues sur {platform}",
        hole=0.3,
        color='Langue',
        color_discrete_sequence=language_colors
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        insidetextorientation='radial',
        marker=dict(line=dict(color='white', width=1))
    )
    
else:
    # Histogramme empilé horizontal pour plusieurs plateformes
    fig = px.bar(
        language_data.sort_values(['Plateforme', 'Pourcentage'], ascending=[True, False]),
        x='Pourcentage',
        y='Plateforme',
        color='Langue',
        orientation='h',
        title="Répartition des langues par plateforme",
        labels={'Pourcentage': 'Pourcentage', 'Plateforme': 'Plateforme'},
        color_discrete_sequence=language_colors
    )
    
    fig.update_layout(
        barmode='stack',
        height=600,
        xaxis_title="Pourcentage",
        yaxis_title="Plateforme",
        legend_title="Langues"
    )

# Affichage du graphique des langues
st.plotly_chart(fig, use_container_width=True)
