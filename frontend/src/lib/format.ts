// Formatage d'affichage uniquement : les valeurs recues ne sont jamais modifiees.

export function percent(score: number, digits = 1): string {
  return `${(score * 100).toLocaleString("fr-FR", { minimumFractionDigits: digits, maximumFractionDigits: digits })} %`;
}

export function bytes(n: number): string {
  if (n < 1024) return `${n} o`;
  if (n < 1024 * 1024) return `${(n / 1024).toLocaleString("fr-FR", { maximumFractionDigits: 1 })} Kio`;
  return `${(n / 1024 / 1024).toLocaleString("fr-FR", { maximumFractionDigits: 1 })} Mio`;
}

export function dims([h, w]: [number, number]): string {
  return `${w} × ${h} px`;
}

export const READY_REASONS: Record<string, string> = {
  MODEL_UNAVAILABLE: "Aucune release de modèle promue n'est servie.",
  SERVICE_UNAVAILABLE: "Le service est temporairement indisponible.",
  POLICY_UNAVAILABLE: "La politique d'admission n'est pas approuvée.",
  CANONICAL_INTERFACE_PENDING: "L'interface canonique du moteur IA V1.2 n'est pas encore livrée.",
  EXAMPLES_UNAVAILABLE: "Aucun exemple autorisé n'est disponible.",
};

export const CAM_REASONS: Record<string, string> = {
  IA_XAI_UNAVAILABLE: "Le moteur n'a pas pu produire une carte fiable pour cette image.",
  RESPONSE_LIMIT: "La carte dépasse la taille de réponse autorisée ; la prédiction reste valide.",
  XAI_RESOURCE_LIMIT: "Ressources insuffisantes pour calculer la carte ; la prédiction reste valide.",
  CLIENT_DISABLED: "Grad-CAM n'a pas été demandée pour cette analyse.",
  PREDICTION_ABSTAINED: "Le modèle s'est abstenu : aucune carte n'est calculée.",
};

export const ERROR_HELP: Record<string, string> = {
  INVALID_MULTIPART: "La requête est mal formée. Recharger la page puis réessayer.",
  FILE_MISSING: "Choisir une image avant de lancer l'analyse.",
  FILE_EMPTY: "Le fichier est vide. Choisir une autre image.",
  INVALID_FORM_FIELD: "Option Grad-CAM invalide.",
  UNSUPPORTED_MEDIA_TYPE: "Seules les images PNG et JPEG sont acceptées, avec une extension cohérente.",
  UPLOAD_FORBIDDEN: "Seuls les exemples autorisés peuvent être analysés.",
  INPUT_TOO_LARGE: "L'image dépasse les limites du service (octets ou dimensions).",
  INPUT_FORMAT: "Format d'image non pris en charge par le moteur.",
  INPUT_DECODE: "L'image est illisible ou corrompue.",
  INPUT_DOMAIN: "Image hors domaine : niveaux de gris attendus, sans transparence, profil ICC ni rotation EXIF.",
  INPUT_PREPROCESS: "L'image ne peut pas être préparée selon la recette du modèle.",
  TOO_MANY_REQUESTS: "Le service est occupé. Réessayer dans un instant.",
  MODEL_UNAVAILABLE: "Aucun modèle promu n'est servi : l'analyse est indisponible.",
  SERVICE_UNAVAILABLE: "Service temporairement indisponible. Réessayer plus tard.",
  INTERNAL_ERROR: "Le service a rencontré une erreur interne ; aucun résultat n'est affiché.",
  GATEWAY_TIMEOUT: "Le délai de réponse a été dépassé.",
};
