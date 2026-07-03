from slack_bolt import App

from listeners import actions, events, views
from listeners.commands import register_commands


def register_listeners(app: App):
    actions.register(app)
    events.register(app)
    views.register(app)
    register_commands(app)

