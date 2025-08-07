from __future__ import annotations
from typing import override
import json
import argparse

'''
A wrapper for actions that records user-specified values.

This is needed so as to determine mid-parse, the values 
that the user specifically provided via command line arguments,
instead of merely the value at that moment provided by the
default implementation of argparse. The default implementation
will give the default value if the user did not specify it.
But if the value is the default, and has never been set, then 
we are free to override it.

It wouldn't work to check the current value against the default,
since, if the user happens to set the value manually to the same
as the default, their value would be overriden.
'''
def _RecordUserValueActionWrapper(action_type):
    class RecordUserValueAction(action_type):

        @override
        def __call__(self, parser, namespace, values, option_string=None):
            if not hasattr(parser, 'user_values'):
                parser.user_values = {}
            parser.user_values[self.dest] = values
            
            super().__call__(parser, namespace, values, option_string)

    return RecordUserValueAction

'''
A custom argparse action that reads a JSON configuration file
and sets the corresponding attributes in the namespace.

The class expects that all other actions have been wrapped by
_RecordUserValueActionWrapper so it can check against user-specified
values.
'''
class _ConfigAction(argparse.Action):
    @override
    def __init__(self, option_strings, dest, nargs=None, const=None, default=None, type=None, choices=None, required=False, help=None, metavar=None):
        super().__init__(option_strings, dest, nargs=nargs, const=const, default=default, type=type, choices=choices, required=required, help=help, metavar=metavar)

    @override
    def __call__(self, parser, namespace, values, option_string=None):
        user_vals = getattr(parser, 'user_values', {})

        with open(values, 'r') as config_file:
            config = json.load(config_file)
        
        for key, value in config.items():
            found = False
            for action in parser._actions:
                if action.dest == key:
                    # only override values if they are not already
                    # set by the user
                    if not action.dest in user_vals:
                        # if the value is not set, then set it now
                        if vars(namespace).get(action.dest, None) is None:
                            setattr(namespace, action.dest, value)
                        else:
                            # otherwise, it may not have been parsed yet,
                            # so only set its default if it, by the end
                            # of parsing, still hasn't been given one
                            action.default = value

                    found = True
                    break

            if not found:
                setattr(namespace, key, value)

class ConfigArgumentParser(argparse.ArgumentParser):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.register('action', 'config', _ConfigAction)

    def add_argument(self, *args, **kwargs):
        action = kwargs.pop('action', 'store')
        if isinstance(action, str):
            action = self._registry_get('action', action)

        return super().add_argument(*args, **kwargs, action=_RecordUserValueActionWrapper(action))

    def add_config_argument(self, *args, **kwargs):
        if len(args) == 0:
            args = ['-c', '--config']
        return self.add_argument(*args, **kwargs, action='config')