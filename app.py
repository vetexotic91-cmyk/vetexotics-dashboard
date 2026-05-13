import sqlite3
import random
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('campaigns.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS campaigns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        budget_usd REAL NOT NULL,
        spend_brl REAL NOT NULL,
        impressions INTEGER NOT NULL,
        clicks INTEGER NOT NULL
    )''')
    c.execute('SELECT COUNT(*) FROM campaigns')
    if c.fetchone()[0] == 0:
        c.execute('INSERT INTO campaigns (name, budget_usd, spend_brl, impressions, clicks) VALUES (?, ?, ?, ?, ?)',
                  ('Campanha Demo Verde', 1000.0, 450.25, 100000, 2500))
        c.execute('INSERT INTO campaigns (name, budget_usd, spend_brl, impressions, clicks) VALUES (?, ?, ?, ?, ?)',
                  ('Campanha Demo Vermelha', 2500.0, 1800.00, 200000, 1500))
    conn.commit()
    conn.close()

@app.route('/')
def dashboard():
    conn = sqlite3.connect('campaigns.db')
    c = conn.cursor()
    c.execute('SELECT * FROM campaigns ORDER BY id DESC')
    rows = c.fetchall()
    campaigns = []
    for row in rows:
        imp = row[4]
        clk = row[5]
        ctr = (clk / imp * 100) if imp > 0 else 0
        color = 'success' if ctr > 2 else 'warning' if ctr > 1 else 'danger'
        campaigns.append({
            'id': row[0],
            'name': row[1],
            'budget_usd': row[2],
            'spend_brl': row[3],
            'impressions': row[4],
            'clicks': row[5],
            'ctr': ctr,
            'budget_str': '${:,.2f}'.format(row[2]),
            'spend_str': 'R$ {:,.2f}'.format(row[3]),
            'impressions_str': '{:,}'.format(row[4]),
            'ctr_str': '{:.2f}%'.format(ctr),
            'color': color
        })
    conn.close()

    html_template = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Dashboard Campanhas</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .card { margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="container mt-5">
        <h1 class="mb-4">Dashboard de Campanhas</h1>
        <div class="row">
            {% for camp in campaigns %}
            <div class="col-md-6 col-lg-4">
                <div class="card bg-{{ camp.color }} text-white">
                    <div class="card-body">
                        <h5 class="card-title">{{ camp.name }}</h5>
                        <p class="card-text">Budget: {{ camp.budget_str }}</p>
                        <p class="card-text">Spend: {{ camp.spend_str }}</p>
                        <p class="card-text">Impressões: {{ camp.impressions_str }}</p>
                        <p class="card-text"><strong>CTR: {{ camp.ctr_str }}</strong></p>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
        <div class="mt-4">
            <a href="/api/campaigns" class="btn btn-primary" target="_blank">Ver API JSON</a>
        </div>
    </div>
</body>
</html>
    """
    return render_template_string(html_template, campaigns=campaigns)

@app.route('/api/campaigns')
def get_campaigns():
    conn = sqlite3.connect('campaigns.db')
    c = conn.cursor()
    c.execute('SELECT * FROM campaigns')
    rows = c.fetchall()
    campaigns = []
    for row in rows:
        imp = row[4]
        clk = row[5]
        ctr = (clk / imp * 100) if imp > 0 else 0
        campaigns.append({
            'id': row[0],
            'name': row[1],
            'budget_usd': row[2],
            'spend_brl': row[3],
            'impressions': imp,
            'clicks': clk,
            'ctr': ctr
        })
    conn.close()
    return jsonify(campaigns)

@app.route('/api/campaigns', methods=['POST'])
def create_campaign():
    data = request.get_json() or {}
    name = data.get('name', f'Nova Campanha {random.randint(1,100)}')
    budget = round(random.uniform(500, 5000), 2)
    spend = round(random.uniform(0, budget * 1.5), 2)
    imp = random.randint(10000, 1000000)
    clk = random.randint(0, int(imp * 0.05))
    conn = sqlite3.connect('campaigns.db')
    c = conn.cursor()
    c.execute('INSERT INTO campaigns (name, budget_usd, spend_brl, impressions, clicks) VALUES (?, ?, ?, ?, ?)',
              (name, budget, spend, imp, clk))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return jsonify({'id': new_id, 'message': 'Criada com sucesso'}), 201

@app.route('/api/campaigns/<int:cid>', methods=['PUT'])
def update_campaign(cid):
    data = request.get_json() or {}
    updates = []
    params = []
    if 'name' in data:
        updates.append('name = ?')
        params.append(data['name'])
    if 'budget_usd' in data:
        updates.append('budget_usd = ?')
        params.append(data['budget_usd'])
    if 'spend_brl' in data:
        updates.append('spend_brl = ?')
        params.append(data['spend_brl'])
    if 'impressions' in data:
        updates.append('impressions = ?')
        params.append(data['impressions'])
    if 'clicks' in data:
        updates.append('clicks = ?')
        params.append(data['clicks'])
    if not updates:
        return jsonify({'error': 'Nenhum campo para atualizar'}), 400
    params.append(cid)
    conn = sqlite3.connect('campaigns.db')
    c = conn.cursor()
    query = 'UPDATE campaigns SET ' + ', '.join(updates) + ' WHERE id = ?'
    c.execute(query, params)
    conn.commit()
    conn.close()
    return jsonify({'message': 'Atualizada com sucesso'})

@app.route('/api/campaigns/<int:cid>', methods=['DELETE'])
def delete_campaign(cid):
    conn = sqlite3.connect('campaigns.db')
    c = conn.cursor()
    c.execute('DELETE FROM campaigns WHERE id = ?', (cid,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Deletada com sucesso'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
