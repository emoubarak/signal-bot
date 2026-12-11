# Ticket #16 : EnvironmentFile du Quadlet ne doit pas révéler le chemin du dépôt personnel.
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTAINER = ROOT / "deploy" / "local" / "signal-bot.container"
DEPLOY_README = ROOT / "deploy" / "local" / "README.md"
PUBLIC_ALLOW = ROOT / ".public-allow"
UPDATE = ROOT / "deploy" / "local" / "update.sh"

GENERIC = "%h/.config/signal-bot/bot.env"


def _environment_file():
    for line in CONTAINER.read_text().splitlines():
        if line.startswith("EnvironmentFile="):
            return line.split("=", 1)[1].strip()
    raise AssertionError("aucune ligne EnvironmentFile dans signal-bot.container")


def test_environment_file_is_generic():
    assert _environment_file() == GENERIC


def test_environment_file_hides_personal_checkout():
    value = _environment_file()
    assert "emoubarak" not in value
    assert "repos" not in value
    assert "signal-bot-secrets" not in value


def test_deploy_readme_documents_generic_location():
    text = DEPLOY_README.read_text()
    assert GENERIC in text or "~/.config/signal-bot/bot.env" in text


def test_deploy_readme_no_longer_mentions_secrets_folder():
    assert "signal-bot-secrets" not in DEPLOY_README.read_text()


def test_update_sh_checks_bot_env_before_restart():
    text = UPDATE.read_text()
    assert "$HOME/.config/signal-bot/bot.env" in text
    check = text.index("$HOME/.config/signal-bot/bot.env")
    assert check < text.index("systemctl --user restart"), \
        "update.sh doit vérifier bot.env avant le restart du service"


def test_public_allow_line_removed():
    lines = PUBLIC_ALLOW.read_text().splitlines()
    assert not any("signal-bot-secrets" in line for line in lines)
    assert not any("%h/repos/emoubarak/signal-bot" in line for line in lines)
