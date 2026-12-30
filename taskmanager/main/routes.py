from . import main

@main.route('/')
def index():
    return 'Hello from main blueprint!'