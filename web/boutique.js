// Interface du TP8 : appelle l'API REST avec fetch, sans framework.
// Sécurité : on n'utilise jamais innerHTML avec des données (risque XSS) ; seulement textContent.

const API = "/api/v1";
const CLE_PANIER = "soukconnect.panierId";

const formaterDH = (centimes) =>
  (centimes / 100).toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " DH";

function element(balise, texte = "", classe = "") {
  const noeud = document.createElement(balise);
  if (texte) noeud.textContent = texte;
  if (classe) noeud.className = classe;
  return noeud;
}

async function appeler(chemin, options = {}) {
  const reponse = await fetch(API + chemin, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (reponse.status === 204) return null;
  const donnees = await reponse.json();
  if (!reponse.ok) {
    const detail = Array.isArray(donnees.detail) ? "Saisie invalide" : donnees.detail;
    throw new Error(detail || `Erreur ${reponse.status}`);
  }
  return donnees;
}

function afficherMessage(id, texte, estErreur = false) {
  const zone = document.getElementById(id);
  zone.textContent = texte;
  zone.classList.toggle("erreur", estErreur);
}

// --- Panier : identifiant gardé dans le navigateur ---------------------------------------
function lirePanierId() {
  try { return localStorage.getItem(CLE_PANIER); } catch { return null; }
}
function ecrirePanierId(id) {
  try { localStorage.setItem(CLE_PANIER, id); } catch { /* navigation privée : on continue */ }
}

async function obtenirPanier() {
  const id = lirePanierId();
  if (id) {
    try { return await appeler(`/paniers/${id}`); } catch { /* panier expiré : on en crée un */ }
  }
  const panier = await appeler("/paniers", { method: "POST" });
  ecrirePanierId(panier.id);
  return panier;
}

// Toute action sur le panier passe ici : on affiche le panier renvoyé, ou l'erreur de l'API.
async function agirSurPanier(chemin, method, corps) {
  try {
    const panier = await obtenirPanier();
    const body = corps && JSON.stringify(corps);
    afficherPanier(await appeler(`/paniers/${panier.id}${chemin}`, { method, body }));
    annoncer(""); // « ajouté au panier » n'est plus forcément vrai
    afficherMessage("message-panier", "");
    return true;
  } catch (erreur) {
    afficherMessage("message-panier", erreur.message, true);
    return false;
  }
}

// Bandeau en bas de l'écran : visible où que l'on soit dans le catalogue.
function annoncer(texte, annulable = false) {
  document.getElementById("texte-ajout").textContent = texte;
  document.getElementById("annuler-ajout").hidden = !annulable;
  document.getElementById("avis-ajout").hidden = !texte;
}

function ouvrirPanier() {
  annoncer("");
  document.getElementById("panier").showModal();
}

function boutonPanier(texte, description, action) {
  const bouton = element("button", texte);
  bouton.type = "button";
  bouton.setAttribute("aria-label", description);
  bouton.addEventListener("click", action);
  return bouton;
}

function lignePanier(ligne) {
  const chemin = `/lignes/${ligne.sku}`;
  const changer = (quantite) => () => agirSurPanier(chemin, "PUT", { quantite });
  const retirer = () => agirSurPanier(chemin, "DELETE");
  const item = element("li");
  const quantites = element("div", "", "quantites");
  quantites.append(
    boutonPanier("−", `Diminuer la quantité de ${ligne.nom}`, ligne.quantite > 1 ? changer(ligne.quantite - 1) : retirer),
    element("span", String(ligne.quantite)),
    boutonPanier("+", `Augmenter la quantité de ${ligne.nom}`, changer(ligne.quantite + 1)),
  );
  const boutonRetirer = boutonPanier("Retirer", `Retirer ${ligne.nom}`, retirer);
  boutonRetirer.className = "retirer";
  item.append(element("span", ligne.nom, "nom"), element("strong", formaterDH(ligne.sous_total)), quantites, boutonRetirer);
  return item;
}

function afficherPanier(panier) {
  const liste = document.getElementById("lignes-panier");
  liste.replaceChildren(...panier.lignes.map(lignePanier));
  if (panier.lignes.length === 0) liste.append(element("li", "Votre panier est vide. Ajoutez un produit depuis le catalogue."));
  document.getElementById("nombre-articles").textContent = panier.nombre_articles;
  document.getElementById("sous-total").textContent = formaterDH(panier.sous_total);
  document.getElementById("frais-livraison").textContent =
    panier.lignes.length && panier.frais_livraison === 0 ? "Offerte" : formaterDH(panier.frais_livraison);
  document.getElementById("total").textContent = formaterDH(panier.total);
  document.getElementById("annuler").disabled = !panier.peut_annuler;
  document.getElementById("retablir").disabled = !panier.peut_retablir;
  document.getElementById("ville").value = panier.ville;
}

function brancherPanier() {
  const dialogue = document.getElementById("panier");
  document.getElementById("ouvrir-panier").addEventListener("click", ouvrirPanier);
  document.getElementById("voir-panier").addEventListener("click", ouvrirPanier);
  document.getElementById("fermer-panier").addEventListener("click", () => dialogue.close());
  dialogue.addEventListener("click", (evenement) => {
    if (evenement.target === dialogue && evenement.clientX < dialogue.getBoundingClientRect().left) dialogue.close();
  });
  document.getElementById("annuler-ajout").addEventListener("click", () => agirSurPanier("/annulation", "POST"));
  document.getElementById("annuler").addEventListener("click", () => agirSurPanier("/annulation", "POST"));
  document.getElementById("retablir").addEventListener("click", () => agirSurPanier("/retablissement", "POST"));
  // La ville change les frais : on les recalcule sans attendre la commande.
  document.getElementById("ville").addEventListener("change", (evenement) =>
    agirSurPanier("/client", "PUT", { ville: evenement.target.value }));
}

// --- Catalogue -------------------------------------------------------------------------------
function carteProduit(produit) {
  const carte = element("li", "", "carte");
  const image = element("img", "", "photo");
  image.src = `images/${produit.sku}.jpg`;
  image.alt = ""; // décorative : le nom du produit suit
  image.loading = "lazy";
  image.addEventListener("error", () => image.replaceWith(element("div", "", "photo"))); // pas de photo
  carte.append(image);
  carte.append(element("h3", produit.nom));
  carte.append(element("p", produit.cooperative ?? "", "cooperative"));
  const stockBas = produit.type === "en_stock" && produit.stock > 0 && produit.stock < 5;
  const libelles = {
    en_stock: stockBas ? `Plus que ${produit.stock} en stock` : `${produit.stock} en stock`,
    sur_mesure: `Sur mesure, prêt en ${produit.delai_livraison_jours} jours`,
    numerique: "Accès en ligne",
  };
  carte.append(element("p", produit.disponible ? libelles[produit.type] : "Épuisé", stockBas ? "etat bas" : "etat"));
  const bouton = element("button", "Ajouter", "bouton");
  bouton.type = "button";
  bouton.setAttribute("aria-label", `Ajouter ${produit.nom} au panier`);
  bouton.disabled = !produit.disponible;
  bouton.addEventListener("click", async () => {
    const ajoute = await agirSurPanier("/lignes", "POST", { sku: produit.sku, quantite: 1 });
    if (ajoute) annoncer(`${produit.nom} ajouté au panier.`, true);
    else annoncer(document.getElementById("message-panier").textContent);
  });
  const achat = element("div", "", "achat");
  achat.append(element("span", formaterDH(produit.prix), "prix"), bouton);
  carte.append(achat);
  return carte;
}

let derniersFiltres = {};

async function chargerProduits(filtres = derniersFiltres) {
  derniersFiltres = filtres;
  for (const carreau of document.querySelectorAll(".carreau")) {
    carreau.setAttribute("aria-pressed", String(carreau.dataset.categorie === filtres.categorie));
  }
  const parametres = new URLSearchParams();
  if (filtres.q) parametres.set("q", filtres.q);
  if (filtres.categorie) parametres.set("categorie", filtres.categorie);
  if (filtres.prixMax) parametres.set("prixMax", String(Number(filtres.prixMax) * 100)); // DH → centimes
  afficherMessage("message-catalogue", "Chargement…");
  try {
    const produits = await appeler(`/produits?${parametres}`);
    document.getElementById("produits").replaceChildren(...produits.map(carteProduit));
    afficherMessage("message-catalogue", produits.length ? "" : "Aucun produit ne correspond. Essayez un autre mot ou cliquez sur « Tout afficher ».");
  } catch (erreur) {
    afficherMessage("message-catalogue", erreur.message, true);
  }
}

async function chargerCategories() {
  const racine = await appeler("/categories");
  const select = document.querySelector("select[name=categorie]");
  const parcourir = (noeud, niveau) => {
    for (const enfant of noeud.enfants) {
      const option = element("option", `${"— ".repeat(niveau)}${enfant.nom} (${enfant.nombre_produits})`);
      option.value = enfant.nom;
      select.append(option);
      parcourir(enfant, niveau + 1);
    }
  };
  parcourir(racine, 0);
}

// --- Commande et assistant -----------------------------------------------------------------
function brancherCommande() {
  const moyen = document.getElementById("moyen");
  moyen.addEventListener("change", () => {
    document.getElementById("champ-carte").hidden = moyen.value !== "carte";
    document.getElementById("champ-telephone").hidden = moyen.value !== "mobile";
  });
  document.getElementById("form-commande").addEventListener("submit", async (evenement) => {
    evenement.preventDefault();
    const formulaire = new FormData(evenement.target);
    try {
      const panier = await obtenirPanier();
      const client = { nom: formulaire.get("nom"), email: formulaire.get("email"), ville: formulaire.get("ville") };
      await appeler(`/paniers/${panier.id}/client`, { method: "PUT", body: JSON.stringify(client) });
      const corps = {
        panier_id: panier.id,
        moyen: formulaire.get("moyen"),
        numero_carte: formulaire.get("numero_carte") || null,
        telephone: formulaire.get("telephone") || null,
      };
      const commande = await appeler("/commandes", { method: "POST", body: JSON.stringify(corps) });
      afficherMessage("message-commande", `Commande ${commande.numero} ${commande.statut} · total ${formaterDH(commande.total)} · livraison estimée sous ${commande.delai_livraison_jours} jours.`);
      afficherPanier(await obtenirPanier());
      chargerProduits(); // les stocks ont changé
    } catch (erreur) {
      afficherMessage("message-commande", erreur.message, true);
    }
  });
}

function brancherAssistant() {
  document.getElementById("exemples").addEventListener("click", (evenement) => {
    if (evenement.target.tagName !== "BUTTON") return;
    const formulaire = document.getElementById("form-assistant");
    formulaire.elements.question.value = evenement.target.textContent;
    formulaire.requestSubmit();
  });
  document.getElementById("form-assistant").addEventListener("submit", async (evenement) => {
    evenement.preventDefault();
    const zone = document.getElementById("reponse-assistant");
    const question = new FormData(evenement.target).get("question");
    zone.replaceChildren(element("p", "Recherche dans les documents de la boutique…"));
    try {
      const reponse = await appeler("/assistant/questions", { method: "POST", body: JSON.stringify({ question }) });
      const sources = reponse.sources.length ? `Sources : ${reponse.sources.join(" ; ")}` : "";
      zone.replaceChildren(element("p", reponse.reponse), element("p", sources, "sources"));
    } catch (erreur) {
      zone.replaceChildren(element("p", erreur.message, "message erreur"));
    }
  });
}

function brancherFiltres() {
  const filtres = document.getElementById("filtres");
  filtres.addEventListener("submit", (evenement) => {
    evenement.preventDefault();
    chargerProduits(Object.fromEntries(new FormData(filtres)));
  });
  filtres.addEventListener("reset", () => chargerProduits({}));
  document.getElementById("zellige").addEventListener("click", (evenement) => {
    const carreau = evenement.target.closest(".carreau");
    if (!carreau) return;
    const { q, categorie, prixMax } = filtres.elements;
    q.value = prixMax.value = "";
    categorie.value = carreau.dataset.categorie;
    filtres.requestSubmit();
    document.getElementById("titre-catalogue").scrollIntoView();
  });
}

brancherFiltres();
brancherPanier();
brancherCommande();
brancherAssistant();
chargerCategories();
chargerProduits();
obtenirPanier().then(afficherPanier).catch(() => {});
