from flask import Flask, request, jsonify, send_from_directory
from datetime import date
from math import isfinite
app = Flask(__name__)
effets = []
champs_totaux = [
    "nominal", "escompte", "commEndos", "fixe",
    "dp", "netHT", "montantTVA", "netTTC"
]
@app.route("/")
def accueil():
    return send_from_directory(app.root_path, "index.html")
def calculer_totaux():
    totaux = {champ: 0 for champ in champs_totaux}
    for effet in effets:
        for champ in champs_totaux:
            totaux[champ] += effet[champ]

    return totaux
@app.route("/api/effets", methods=["GET"])
def obtenir_effets():
    return jsonify({
        "effets": effets,
        "totaux": calculer_totaux()
    })
@app.route("/api/effets", methods=["POST"])
def ajouter_effet():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"erreur": "Données invalides."}), 400
    ref = str(data.get("ref", "")).strip()
    client = str(data.get("client", "")).strip()
    echeance = str(data.get("echeance", "")).strip()

    if not ref or not client or not echeance:
        return jsonify({"erreur": "Tous les champs sont obligatoires."}), 400
    try:
        date.fromisoformat(echeance)
    except ValueError:
        return jsonify({"erreur": "Date d'échéance invalide."}), 400
    if any(e["ref"] == ref for e in effets):
        return jsonify({"erreur": "Référence déjà utilisée !"}), 409
    try:
        nominal = float(data["nominal"])
        jours = int(data["jours"])
        taux = float(data["taux"])
        endos = float(data["endos"])
        fixe = float(data["fixe"])
        dp = float(data["dp"])
        tva = float(data["tva"])

    except (KeyError, TypeError, ValueError):
        return jsonify({"erreur": "Vérifiez les données numériques."}), 400

    nombres = [nominal, taux, endos, fixe, dp, tva]

    if not all(isfinite(x) for x in nombres):
        return jsonify({"erreur": "Les valeurs doivent être finies."}), 400

    if nominal <= 0 or jours < 0 or any(x < 0 for x in nombres[1:]):
        return jsonify({"erreur": "Vérifiez les données !"}), 400
    escompte = nominal * taux * jours / 36000
    comm_endos = escompte * endos / 100
    net_ht = nominal - escompte - comm_endos - fixe
    montant_tva = fixe * tva / 100
    net_ttc = net_ht - montant_tva
    effet = {
        "ref": ref,
        "client": client,
        "nominal": nominal,
        "echeance": echeance,
        "jours": jours,
        "escompte": escompte,
        "commEndos": comm_endos,
        "fixe": fixe,
        "dp": dp,
        "netHT": net_ht,
        "montantTVA": montant_tva,
        "netTTC": net_ttc
    }

    effets.append(effet)

    return jsonify({
        "message": "Effet ajouté avec succès.",
        "effet": effet,
        "effets": effets,
        "totaux": calculer_totaux()
    }), 201
@app.route("/api/effets/<string:ref>", methods=["DELETE"])
def supprimer_effet(ref):
    for effet in effets:
        if effet["ref"] == ref:
            effets.remove(effet)
            return jsonify({
                "message": "Effet supprimé.",
                "effets": effets,
                "totaux": calculer_totaux()
            })

    return jsonify({"erreur": "Effet introuvable."}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
