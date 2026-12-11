"""Skupna pomoč v slovenščini za programe v ukazni vrstici."""
import argparse
import sys


class HelpFormatter(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, prefix="Uporaba: ")


class ArgumentParser(argparse.ArgumentParser):
    def __init__(self, description):
        super().__init__(description=description, add_help=False, formatter_class=HelpFormatter)
        self.options = self.add_argument_group("Možnosti")
        self.options.add_argument("-h", "--help", action="help", help="prikaži navodila in končaj")

    def error(self, message):
        # argparse pri teh napakah poda že sestavljeno besedilo z vrednostjo argumenta.
        if message.startswith("argument "):
            option, _, reason = message.removeprefix("argument ").partition(": ")
            if reason == "expected one argument":
                message = f"Možnosti {option} manjka vrednost."
            elif reason.startswith("invalid int value: "):
                message = f"Možnost {option} zahteva celo število. Vnesli ste {reason.split(': ', 1)[1]}."
            elif reason.startswith("invalid choice: "):
                message = f"Neveljavna vrednost za {option}. Dovoljene vrednosti so navedene zgoraj."
        elif message.startswith("unrecognized arguments: "):
            message = "Neprepoznani argumenti: " + message.removeprefix("unrecognized arguments: ")
        elif message.startswith("ambiguous option: "):
            message = "Dvoumna možnost: " + message.removeprefix("ambiguous option: ").replace(
                " could match ", ". Uporabite eno od možnosti ")
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: {message}\n")
