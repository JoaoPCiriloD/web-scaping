from flask import Flask, render_template_string
import pandas as pd

app = Flask(__name__)
@app.route('/')
def home():
    df = pd.read_excel('dados.xlsx')
    tabela_html = df.to_html(classes='table table-striped', index=False)
    return render_template_string("""
        <h1>Dados Coletados</h1>                       
        {{ tabela|safe }}
    """, tabela = tabela_html)

if __name__ == "__main__":
    app.run(debug=True)
