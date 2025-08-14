#!/usr/bin/env python3
from flask import Flask, render_template, request, redirect, url_for
from PricingPrototype import DataManager, LegalCalculator
import os

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Initialize calculator
calculator = LegalCalculator()

# Make config available to all templates
@app.context_processor
def inject_config():
    return {
        'levels': calculator.config['experience_levels'],
        'services': calculator.config['modular_services']
    }

# Web Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/integrated', methods=['GET', 'POST'])
def integrated_quote():
    if request.method == 'POST':
        client_name = request.form.get('client_name', '')
        client_email = request.form.get('client_email', '')
        
        resources = []
        total_cost = 0
        total_hours = 0
        
        # Process all resources
        i = 1
        while f'level_{i}' in request.form:
            level = request.form[f'level_{i}']
            hours = float(request.form.get(f'hours_{i}', 0))
            hourly_rate = calculator.config['experience_levels'][level]['hourly_rate']
            cost = hours * hourly_rate
            
            resources.append({
                'experience_level': level,
                'level_name': calculator.config['experience_levels'][level]['name'],
                'hourly_rate': hourly_rate,
                'hours': hours,
                'cost': cost
            })
            
            total_cost += cost
            total_hours += hours
            i += 1
        
        if resources:
            quote = {
                'type': 'integrated',
                'client_name': client_name,
                'client_email': client_email,
                'resources': resources,
                'total_cost': total_cost,
                'total_hours': total_hours
            }
            
            if 'save' in request.form:
                quote_id = calculator.data_manager.save_quote(quote)
                return redirect(url_for('quote_detail', quote_id=quote_id))
            
            return render_template('integrated.html', 
                                levels=calculator.config['experience_levels'],
                                summary=quote,
                                preview=True)
    
    return render_template('integrated.html', levels=calculator.config['experience_levels'])

@app.route('/modular', methods=['GET', 'POST'])
def modular_quote():
    if request.method == 'POST':
        client_name = request.form.get('client_name', '')
        client_email = request.form.get('client_email', '')
        selected_services = []
        total_cost = 0
        
        # Process selected services
        for key, value in request.form.items():
            if key.startswith('service_'):
                category, service_name = value.split('|', 1)
                price = calculator.config['modular_services'][category][service_name]
                selected_services.append({
                    'category': category,
                    'name': service_name,
                    'price': price
                })
                total_cost += price
        
        if selected_services:
            quote = {
                'type': 'modular',
                'client_name': client_name,
                'client_email': client_email,
                'services': selected_services,
                'total_cost': total_cost
            }
            
            if 'save' in request.form:
                quote_id = calculator.data_manager.save_quote(quote)
                return redirect(url_for('quote_detail', quote_id=quote_id))
            
            return render_template('modular.html',
                                summary=quote,
                                preview=True)
    
    return render_template('modular.html')

# In app.py, modify the /quotes route
@app.route('/quotes')
def view_quotes():
    quotes = calculator.data_manager.get_quotes()
    search_query = request.args.get('search', '').lower()
    
    if search_query:
        quotes = {
            qid: q for qid, q in quotes.items()
            if (search_query in q.get('client_name', '').lower() or 
                search_query in q.get('client_email', '').lower())
        }
    return render_template('quotes.html', quotes=quotes)

@app.route('/quote/<quote_id>')
def quote_detail(quote_id):
    quotes = calculator.data_manager.get_quotes()
    quote = quotes.get(quote_id)
    if not quote:
        return redirect(url_for('view_quotes'))
    return render_template('quote_detail.html', quote=quote)

@app.route('/config', methods=['GET', 'POST'])
def manage_config():
    if request.method == 'POST':
        # Handle configuration updates
        if 'update_rates' in request.form:
            for level in calculator.config['experience_levels']:
                new_rate = request.form.get(f'rate_{level}')
                if new_rate:
                    calculator.config['experience_levels'][level]['hourly_rate'] = float(new_rate)
            
            calculator.data_manager.save_config(calculator.config)
        
        elif 'add_service' in request.form:
            category = request.form.get('category')
            service_name = request.form.get('service_name')
            price = float(request.form.get('price'))
            
            if category not in calculator.config['modular_services']:
                calculator.config['modular_services'][category] = {}
            
            calculator.config['modular_services'][category][service_name] = price
            calculator.data_manager.save_config(calculator.config)
        
        return redirect(url_for('manage_config'))
    
    return render_template('config.html')

if __name__ == '__main__':
    app.run(debug=True)