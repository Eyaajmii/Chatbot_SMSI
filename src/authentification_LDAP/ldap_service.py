
"""import os
from dataclasses import dataclass, field

from dotenv import load_dotenv
from ldap3 import Server, Connection, ALL, SUBTREE
from ldap3.core.exceptions import LDAPBindError, LDAPException

load_dotenv()

LDAP_URL = os.getenv("LDAP_URL", "ldap://localhost:389")
LDAP_USER_BASE_DN = os.getenv("LDAP_USER_BASE_DN", "ou=users,dc=votrecompagnie,dc=com")
LDAP_GROUP_BASE_DN = os.getenv(
    "LDAP_GROUP_BASE_DN", "ou=groups,dc=votrecompagnie,dc=com"
)

LDAP_USER_FILTER_TEMPLATE = os.getenv("LDAP_USER_FILTER", "(uid={username})")

# Compte technique en lecture seule (bind + recherche)
LDAP_BIND_DN = os.getenv("LDAP_BIND_DN")
LDAP_BIND_PASSWORD = os.getenv("LDAP_BIND_PASSWORD")

# Noms des groupes LDAP -> roles applicatifs
LDAP_GROUP_ADMIN = os.getenv("LDAP_GROUP_ADMIN", "Admins")
LDAP_GROUP_MANAGER = os.getenv("LDAP_GROUP_MANAGER", "Managers")


@dataclass
class LdapUser:
    dn: str
    username: str
    email: str | None = None
    full_name: str | None = None
    service: str | None = None
    groups: list[str] = field(default_factory=list)
    role: str = "Utilisateur"


class LdapAuthError(Exception):
    pass


def _get_service_connection() -> Connection:
    # Ouvre une connexion LDAP avec le compte technique
    server = Server(LDAP_URL, get_info=ALL)
    conn = Connection(
        server, user=LDAP_BIND_DN, password=LDAP_BIND_PASSWORD, auto_bind=True
    )
    return conn


def _find_user_entry(conn: Connection, username: str):
    # Recherche l'entrée LDAP correspondant au username. Retourne l'entry ldap3 ou None.
    search_filter = LDAP_USER_FILTER_TEMPLATE.format(username=username)

    conn.search(
        search_base=LDAP_USER_BASE_DN,
        search_filter=search_filter,
        search_scope=SUBTREE,
        attributes=["cn", "mail", "uid", "sAMAccountName", "department"],
    )

    if not conn.entries:
        return None
    return conn.entries[0]


def _get_user_groups(conn: Connection, user_dn: str) -> list[str]:
    # Retourne la liste des noms (cn) des groupes dont l'utilisateur est membre.
    conn.search(
        search_base=LDAP_GROUP_BASE_DN,
        search_filter=f"(member={user_dn})",
        search_scope=SUBTREE,
        attributes=["cn"],
    )

    groups = []
    for entry in conn.entries:
        if "cn" in entry:
            groups.append(str(entry.cn.value))
    return groups


# Option 1:tous les admins sont des administrateurs (LDAP pur)
# Option 2 : (CHANGER LE CODE ) inon tu peux spécifier a partir de la table dans la base qui est un admin **Manuellement**
def _map_groups_to_role(groups: list[str]) -> str:
    if LDAP_GROUP_ADMIN in groups:
        return "Administrateur"
    return "Utilisateur"


def authenticate(username: str, password: str) -> LdapUser:
    
    #Authentifie un utilisateur contre LDAP et retourne ses infos + rôle mappé.
    # Étapes :
      #1. Bind avec le compte technique pour chercher l'utilisateur.
      #2. Bind direct avec le DN de l'utilisateur + son mot de passe -> valide le mot de passe.
      #3. Recherche des groupes LDAP de l'utilisateur.
      #4. Mapping des groupes vers un rôle applicatif.
    #Lève LdapAuthError si l'utilisateur n'existe pas ou si le mot de passe est invalide.
    if not username or not password:
        raise LdapAuthError("Nom d'utilisateur et mot de passe requis")

    try:
        service_conn = _get_service_connection()
    except LDAPException as exc:
        raise LdapAuthError(
            f"Impossible de se connecter au serveur LDAP : {exc}"
        ) from exc

    try:
        entry = _find_user_entry(service_conn, username)
        if entry is None:
            raise LdapAuthError("Utilisateur introuvable dans LDAP")

        user_dn = entry.entry_dn

        # Vérification du mot de passe : bind direct avec le DN de l'utilisateur.
        # C'est CE bind qui valide réellement le mot de passe (pas le compte technique).
        try:
            user_conn = Connection(service_conn.server, user=user_dn, password=password)
            if not user_conn.bind():
                raise LdapAuthError("Identifiants invalides")
        except LDAPBindError as exc:
            raise LdapAuthError("Identifiants invalides") from exc
        finally:
            try:
                user_conn.unbind()
            except Exception:
                pass

        # Récupération des groupes et mapping du rôle
        groups = _get_user_groups(service_conn, user_dn)
        role = _map_groups_to_role(groups)

        return LdapUser(
            dn=user_dn,
            username=username,
            email=str(entry.mail.value) if "mail" in entry and entry.mail else None,
            full_name=str(entry.cn.value) if "cn" in entry and entry.cn else None,
            service=(
                str(entry.department.value)
                if "department" in entry and entry.department
                else None
            ),
            groups=groups,
            role=role,
        )

    finally:
        service_conn.unbind()
"""