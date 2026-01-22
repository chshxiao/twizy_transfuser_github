try:
    import sys

    if '/opt/project/common' not in sys.path:
        sys.path.append('/opt/project/common')
except Exception:
    raise

import click

from click_commands.hostmodel import hostmodel
from click_commands.vistwizylogs import vistwizylogs

if __name__ == "__main__":
    cli = click.Group()
    cli.add_command(hostmodel)
    cli.add_command(vistwizylogs)
    cli()
