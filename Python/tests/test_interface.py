from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[2] / "GUI" / "app.py"


def test_navigation_modes_et_recalcul():
    app = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not app.exception
    # Le démarrage se fait en C. Exercer explicitement le parcours historique B.
    app.sidebar.radio[0].set_value(app.sidebar.radio[0].options[1]).run()
    app.button[0].click().run()
    assert app.title[0].value == "Paramètres de simulation"
    app.slider(key="param-evap").set_value(66.0)
    next(button for button in app.button if button.label == "Appliquer et recalculer").click().run()
    assert not app.exception
    assert app.session_state["projet-parametres"].evaporation == 0.66
    next(button for button in app.button if button.label == "Restaurer le cas nominal").click().run()
    assert app.session_state["projet-parametres"].evaporation == 0.60
    for mode in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(mode).run()
        for page in app.sidebar.radio[1].options:
            app.sidebar.radio[1].set_value(page).run()
            assert not app.exception, (mode, page, app.exception)
