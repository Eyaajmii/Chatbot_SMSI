
# Ce module définit la logique d'authentification des collaborateurs à l'aide
# de l'annuaire d'entreprise (Active Directory / LDAP).
#
# NOTE IMPORTANTE :
# Pour respecter les politiques de confidentialité de la compagnie durant la
# phase de développement du POC, tout le code ci-dessous est commenté. 
# Ce module est prêt à être activé lors de l'intégration réelle du SI [1, 2].
# ==============================================================================

# import ldap3
# from ldap3 import Server, Connection, ALL, SIMPLE
# from src.config import LDAP_SERVER, LDAP_DOMAIN, LDAP_BASE_DN

# def authenticate_user_via_ldap(username, password):
#     """
#     Tente d'authentifier un utilisateur via l'annuaire LDAP de la compagnie.
#     
#     Paramètres :
#         username (str) : Identifiant de session (ex: collaborateur)
#         password (str) : Mot de passe de l'utilisateur
#         
#     Retourne :
#         dict : Informations de l'utilisateur (username, role, email) si succès
#         None : Si l'authentification échoue ou si le serveur est inaccessible
#     """
#     # 1. Configuration de la connexion au serveur LDAP de l'entreprise
#     # server_address = LDAP_SERVER  # Récupéré depuis config.py (ex: "ldaps://ldap.comar.tn:636")
#     # server = Server(server_address, get_info=ALL)
#     
#     # 2. Formater le User Principal Name (UPN) pour l'authentification
#     # user_dn = f"{username}@{LDAP_DOMAIN}"  # ex: "j.doe@comar.tn"
#     
#     # try:
#     #     # 3. Tentative de liaison (Bind) avec le serveur LDAP
#     #     # Si les identifiants sont invalides, une exception de connexion sera levée.
#     #     conn = Connection(
#     #         server, 
#     #         user=user_dn, 
#     #         password=password, 
#     #         authentication=SIMPLE, 
#     #         check_names=True
#     #     )
#     #     
#     #     # Exécuter la liaison
#     #     if not conn.bind():
#     #         print(f"❌ Échec d'authentification LDAP pour l'utilisateur {username}")
#     #         return None
#     #     
#     #     # 4. Récupération des informations complémentaires & Habilitations (Groupes)
#     #     # Cette étape permet de vérifier si l'utilisateur appartient au groupe Admin / RSSI.
#     #     # search_filter = f"(&(objectClass=user)(sAMAccountName={username}))"
#     #     # conn.search(
#     #     #     search_base=LDAP_BASE_DN, 
#     #     #     search_filter=search_filter, 
#     #     #     attributes=['displayName', 'mail', 'memberOf']
#     #     # )
#     #     
#     #     # user_info = {"username": username, "role": "user", "display_name": username}
#     #     
#     #     # if conn.entries:
#     #     #     entry = conn.entries
#     #     #     user_info["display_name"] = entry.displayName.value if 'displayName' in entry else username
#     #     #     user_info["email"] = entry.mail.value if 'mail' in entry else ""
#     #     #     
#     #     #     # Extraction des groupes pour attribuer le rôle d'administrateur
#     #     #     groups = entry.memberOf.values if 'memberOf' in entry else []
#     #     #     # Si l'utilisateur appartient au groupe de sécurité de l'équipe sécurité (ex: 'SG_RSSI_Admins')
#     #     #     if any('SG_RSSI_Admins' in group for group in groups):
#     #     #         user_info["role"] = "admin"
#     #     
#     #     # # Fermeture propre de la session LDAP
#     #     # conn.unbind()
#     #     # return user_info
#     #     
#     #     # Remplacement temporaire pour le POC (retourne l'utilisateur connecté sans contrôle de groupe)
#     #     # conn.unbind()
#     #     # return {"username": username, "role": "user", "display_name": username}
#     #     
#     # except Exception as e:
#     #     print(f"⚠️ Erreur technique lors de la connexion LDAP : {e}")
#     #     return None