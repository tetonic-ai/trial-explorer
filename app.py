from flask import Flask, render_template, request, jsonify
import requests
import time

app = Flask(__name__)

# ClinicalTrials.gov API base URL
API_BASE_URL = "https://clinicaltrials.gov/api/v2/studies"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search_trials():
    try:
        data = request.json
        search_text = data.get('query', '').strip()
        max_results = data.get('maxResults', 20)
        status_filter = data.get('status', '')

        if not search_text:
            return jsonify({'error': 'Please enter a search query'}), 400

        # Build API parameters
        params = {
            'query.cond': search_text,
            'pageSize': min(max_results, 100)
        }

        # Add status filter if specified
        if status_filter:
            params['filter.overallStatus'] = status_filter

        # Make API request
        response = requests.get(API_BASE_URL, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        # Parse and format results
        trials = []
        studies = data.get('studies', [])

        for study in studies:
            protocol_section = study.get('protocolSection', {})
            identification_module = protocol_section.get('identificationModule', {})
            status_module = protocol_section.get('statusModule', {})
            description_module = protocol_section.get('descriptionModule', {})
            eligibility_module = protocol_section.get('eligibilityModule', {})
            contacts_locations_module = protocol_section.get('contactsLocationsModule', {})

            trial_info = {
                'nctId': identification_module.get('nctId', 'N/A'),
                'title': identification_module.get('officialTitle') or identification_module.get('briefTitle', 'No title available'),
                'status': status_module.get('overallStatus', 'Unknown'),
                'phase': protocol_section.get('designModule', {}).get('phases', ['N/A'])[0] if protocol_section.get('designModule', {}).get('phases') else 'N/A',
                'briefSummary': description_module.get('briefSummary', 'No summary available'),
                'conditions': protocol_section.get('conditionsModule', {}).get('conditions', []),
                'interventions': [],
                'locations': [],
                'eligibility': eligibility_module.get('eligibilityCriteria', 'Not specified')
            }

            # Extract interventions
            interventions_module = protocol_section.get('armsInterventionsModule', {})
            for intervention in interventions_module.get('interventions', []):
                trial_info['interventions'].append({
                    'type': intervention.get('type', 'N/A'),
                    'name': intervention.get('name', 'N/A')
                })

            # Extract locations
            locations = contacts_locations_module.get('locations', [])
            for location in locations[:5]:  # Limit to first 5 locations
                trial_info['locations'].append({
                    'facility': location.get('facility', 'N/A'),
                    'city': location.get('city', ''),
                    'state': location.get('state', ''),
                    'country': location.get('country', 'N/A')
                })

            trials.append(trial_info)

        return jsonify({
            'success': True,
            'totalCount': data.get('totalCount', 0),
            'trials': trials
        })

    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/trial/<nct_id>', methods=['GET'])
def get_trial_details(nct_id):
    try:
        url = f"{API_BASE_URL}/{nct_id}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        return jsonify(response.json())

    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Failed to fetch trial details: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
