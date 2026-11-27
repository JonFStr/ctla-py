#!/usr/local/bin/python -u
# Make all "Auszeit"-VODs unlisted after 3 months
import datetime
import logging
from argparse import Namespace
from datetime import timezone

import config
from yt.YouTube import YouTube

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

TITLE_PART = 'Auszeit-Gottesdienst'  # Filter string for broadcasts


def init_config():
    config.args.parsed = Namespace(config=open('./ctla_config.json'))
    config.load()


def unlist_old_broadcasts(yt: YouTube):
    log.info('Enumerating and unlisting old broadcasts…')
    cutoff_date = datetime.datetime.now(timezone.utc) - datetime.timedelta(days=90)

    for broadcast in yt.get_completed_broadcasts():
        if TITLE_PART not in broadcast['snippet']['title']:
            continue  # Ignore non-Auszeit
        if broadcast['status']['privacyStatus'] != 'public':
            continue  # Ignore non-public
        if not broadcast['snippet']['scheduledEndTime']:
            continue  # End-Time not given, ignore
        broadcast_end = datetime.datetime.fromisoformat(broadcast['snippet']['scheduledEndTime'])
        if broadcast_end < cutoff_date:
            log.info(f'Unlisting broadcast {broadcast['id']}…')
            yt.set_broadcast_info(broadcast, privacy='unlisted')


if __name__ == '__main__':
    log.info('Initializing script…')

    init_config()
    _yt = YouTube()

    unlist_old_broadcasts(_yt)

    log.info('Done.')
