import requests
import pytz 
from ..utils.utils import extract_correspondence

# Fonction utilitaire
def extract_intermodal_correspondences(sections, feedback):
    """Extrait les sections TC d'un itinéraire intermodal."""
    tz = pytz.timezone('Europe/Paris')
    correspondences = []
    for s in sections:
        if s.get("type") != "transit":
            continue
        try:
            correspondences.append(extract_correspondence(s, tz))
        except KeyError as e:
            feedback.pushWarning(f"Correspondance intermodale incomplète (clé manquante : {e})")
    return correspondences

def tpVoitTC(s_olng, s_olat, s_dlng, s_dlat,type_heure,formatted_datetime, keyhere,feedback):
    try:
        url =   f'https://intermodal.router.hereapi.com/v8/routes?destination={s_dlat},{s_dlng}&origin={s_olat},{s_olng}&departureTime={formatted_datetime}&taxi[enable]=&rented[enable]&via=place:parkingLot;strategy=diverseChoices&vehicle[enable]=routeHead&vehicle[modes]=car&transit[enable]=routeTail&return=travelSummary&apiKey={keyhere}'
        # Envoyer une requête GET
        response = requests.get(url)
        # Convertir la réponse en JSON
        data = response.json()
        # Extraire les durées
        voiture_tc_time = 0
        # Parcours des sections de l'itinéraire
        for section in data.get("routes", [])[0].get("sections", []):
            # Ajouter la durée du trajet
            if "travelSummary" in section and "duration" in section["travelSummary"]:
                voiture_tc_time += section["travelSummary"]["duration"]

            # Ajouter le temps de stationnement s'il existe
            if "postActions" in section:
                for action in section["postActions"]:
                    if action.get("action") == "park":
                        voiture_tc_time += action.get("duration", 0)

        sections = data.get("routes", [])[0].get("sections", [])
        voiture_tc_corr = extract_intermodal_correspondences(sections, feedback)
        
        voiture_tc_time = int(voiture_tc_time / 60)
        print(f"Temps en voiture + tc : {voiture_tc_time} minutes")

        # Retourner les durées trouvées
        
        return voiture_tc_time, voiture_tc_corr
    except Exception as e:
        feedback.pushWarning(f"Erreur temps Voiture + TC : {e}")
        return 9999, None
    
def tpVeloTC(s_olng, s_olat, s_dlng, s_dlat,type_heure,formatted_datetime, keyhere,feedback):
    try:
        url =   f'https://intermodal.router.hereapi.com/v8/routes?destination={s_dlat},{s_dlng}&origin={s_olat},{s_olng}&departureTime={formatted_datetime}&taxi[enable]=&rented[enable]&vehicle[modes]=bicycle&vehicle[enable]=routeTail,routeHead&transit[enable]=routeHead,routeTail,entireRoute&return=travelSummary&apiKey={keyhere}'
        # Envoyer une requête GET
        response = requests.get(url)
        # Convertir la réponse en JSON
        data = response.json()
        # Extraire les durées
        velo_tc_time = 0
        # Parcours des sections de l'itinéraire
        for section in data.get("routes", [])[0].get("sections", []):
            # Ajouter la durée du trajet
            if "travelSummary" in section and "duration" in section["travelSummary"]:
                velo_tc_time += section["travelSummary"]["duration"]

            # Ajouter le temps de stationnement s'il existe
            if "postActions" in section:
                for action in section["postActions"]:
                    if action.get("action") == "park":
                        velo_tc_time += action.get("duration", 0)
        
        sections = data.get("routes", [])[0].get("sections", [])
        velo_tc_corr = extract_intermodal_correspondences(sections, feedback)
        
        velo_tc_time = int(velo_tc_time / 60)
        print(f"Temps en vélo + tc : {velo_tc_time} minutes")

        # Retourner les durées trouvées
        return velo_tc_time, velo_tc_corr
    except Exception as e:
        print(e)
        feedback.pushWarning(f"Erreur temps Vélo + TC + Vélo: {e} ")
        return 9999, None
