from configparser import RawConfigParser
import logging
import os

logger = logging.getLogger(__name__)
parser = RawConfigParser()

def load_config():
    global parser

    parser.read("app/config.cfg")
    logger.info(f"Loaded config from app/config.cfg")

    for section in parser.sections():
        logger.info(f"{section}")
        for option in parser.options(section):
            logger.info(f"\t - {option: <10}: {parser.get(section, option)}")

    for options in ["server_host", "server_port", "loki_url"]:
        if os.environ.get(options) is not None:
            section, option = options.split("_")
            parser.set(section, option, os.environ.get(options))

            logger.info(f"Overriding {section}.{option}: {parser.get(section, option)} -> {os.environ.get(options)}")

    return parser