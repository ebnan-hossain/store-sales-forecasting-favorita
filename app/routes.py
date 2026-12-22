
from flask import Blueprint, render_template, request, jsonify, current_app

from app.predictor import make_prediction
from app.feature_builder import get_input_options

from app.analytics import (
    get_store_sales_comparison,
    get_all_families_promotion_analysis,
    get_individual_family_promotion_analysis
)

main = Blueprint('main', __name__)


@main.route('/')
def index():
    return render_template('index.html')


@main.route('/api/options', methods=['GET'])
def get_options():
    """
    Return valid dashboard input options.
    """

    feature_data = current_app.config['FEATURE_DATA']

    options = get_input_options(feature_data)

    return jsonify(options)


@main.route('/api/predict', methods=['POST'])
def predict():
    """
    Receive user inputs and return predicted sales.
    """

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                'success': False,
                'error': 'Invalid JSON request.'
            }), 400

        required_fields = [
            'store_nbr',
            'family',
            'forecast_date',
            'onpromotion'
        ]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return jsonify({
                'success': False,
                'error': f"Missing fields: {', '.join(missing_fields)}"
            }), 400

        result = make_prediction(
            model=current_app.config['MODEL'],
            feature_data=current_app.config['FEATURE_DATA'],
            store_nbr=data['store_nbr'],
            family=data['family'],
            forecast_date=data['forecast_date'],
            onpromotion=data['onpromotion']
        )

        return jsonify({
            'success': True,
            'predicted_sales': round(result, 4)
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            'success': False,
            'error': str(error)
        }), 400

    except Exception:
        current_app.logger.exception(
            "Unexpected prediction error."
        )

        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred while generating the prediction.'
        }), 500

@main.route('/api/analytics/stores', methods=['POST'])
def store_sales_comparison():
    """
    Return predicted sales comparisons across stores.
    """

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                'success': False,
                'error': 'Invalid JSON request.'
            }), 400

        required_fields = [
            'family',
            'forecast_date',
            'onpromotion'
        ]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return jsonify({
                'success': False,
                'error': f"Missing fields: {', '.join(missing_fields)}"
            }), 400

        show_all = data.get('show_all', False)

        if not isinstance(show_all, bool):
            return jsonify({
                'success': False,
                'error': 'show_all must be true or false.'
            }), 400

        results = get_store_sales_comparison(
            model=current_app.config['MODEL'],
            feature_data=current_app.config['FEATURE_DATA'],
            family=data['family'],
            forecast_date=data['forecast_date'],
            onpromotion=data['onpromotion'],
            show_all=show_all
        )

        return jsonify({
            'success': True,
            'results': results
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            'success': False,
            'error': str(error)
        }), 400

    except Exception:
        current_app.logger.exception(
            "Unexpected store comparison error."
        )

        return jsonify({
            'success': False,
            'error': 'Unable to generate store comparison.'
        }), 500

@main.route('/api/analytics/promotion/all-families', methods=['POST'])
def all_families_promotion_analysis():
    """
    Return promotion scenario analysis for all product families.
    """

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                'success': False,
                'error': 'Invalid JSON request.'
            }), 400

        required_fields = [
            'store_nbr',
            'forecast_date',
            'onpromotion'
        ]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return jsonify({
                'success': False,
                'error': f"Missing fields: {', '.join(missing_fields)}"
            }), 400

        results = get_all_families_promotion_analysis(
            model=current_app.config['MODEL'],
            feature_data=current_app.config['FEATURE_DATA'],
            store_nbr=data['store_nbr'],
            forecast_date=data['forecast_date'],
            selected_quantity=data['onpromotion']
        )

        return jsonify({
            'success': True,
            'results': results
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            'success': False,
            'error': str(error)
        }), 400

    except Exception:
        current_app.logger.exception(
            "Unexpected all-families promotion analysis error."
        )

        return jsonify({
            'success': False,
            'error': 'Unable to generate all-families promotion analysis.'
        }), 500

@main.route('/api/analytics/promotion/individual-family', methods=['POST'])
def individual_family_promotion_analysis():
    """
    Return promotion scenario analysis for one product family.
    """

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                'success': False,
                'error': 'Invalid JSON request.'
            }), 400

        required_fields = [
            'store_nbr',
            'family',
            'forecast_date',
            'onpromotion'
        ]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return jsonify({
                'success': False,
                'error': f"Missing fields: {', '.join(missing_fields)}"
            }), 400

        results = get_individual_family_promotion_analysis(
            model=current_app.config['MODEL'],
            feature_data=current_app.config['FEATURE_DATA'],
            store_nbr=data['store_nbr'],
            family=data['family'],
            forecast_date=data['forecast_date'],
            selected_quantity=data['onpromotion']
        )

        return jsonify({
            'success': True,
            'results': results
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            'success': False,
            'error': str(error)
        }), 400

    except Exception:
        current_app.logger.exception(
            "Unexpected individual-family promotion analysis error."
        )

        return jsonify({
            'success': False,
            'error': 'Unable to generate individual-family promotion analysis.'
        }), 500