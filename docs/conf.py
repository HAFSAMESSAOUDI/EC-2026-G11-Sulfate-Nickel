project = 'G11 — Production de sulfate de nickel hexahydraté (NiSO₄·6H₂O) de qualité batterie'
author = 'ABAACH Maroua et AMMAR Olaya'
copyright = '2026, ' + author
language = 'fr'
extensions = ['sphinx.ext.githubpages']
html_theme = 'alabaster'
html_title = project
html_static_path = ['_static']
html_css_files = ['custom.css']
html_theme_options = {'fixed_sidebar': True, 'page_width':'1100px','sidebar_width':'265px','show_powered_by':False}
html_sidebars = {'**':['about.html','searchbox.html','navigation.html']}
exclude_patterns = ['_build','Thumbs.db','.DS_Store']
nitpicky = True
html_use_index = False
html_show_sourcelink = False

# Le navigateur peut afficher les équations hors connexion.
def equations_locales(app, doctree, docname):
    if app.builder.format != 'html':
        return
    from docutils import nodes
    from docutils.utils.math.latex2mathml import tex2mathml
    for node in list(doctree.findall(nodes.math_block)):
        markup = tex2mathml(node.astext(), as_block=True)
        node.replace_self(nodes.raw('', '<div class="math">'+markup+'</div>', format='html'))

def setup(app):
    app.connect('doctree-resolved', equations_locales)
