import click

shared_options = [
    click.option('--model_factory', type=click.Choice(['full', 'head']), default='full'),
    click.option('--model_loading_scheme', default=':new'),
    click.option('--cache_hostmodel/--no-cache_hostmodel', default=False, help="Specifies whether to cache hostmodel data."),
]


def add_options(options):
    def _add_options(func):
        for option in reversed(options):
            func = option(func)
        return func
    return _add_options
