
def test_import_app():
    import importlib
    m = importlib.import_module('mother_dashboard.app')
    assert hasattr(m, 'create_app')
    app = m.create_app()
    assert app.name
