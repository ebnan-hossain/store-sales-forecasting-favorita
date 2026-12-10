
from app.predictor import make_prediction



def get_store_sales_comparison(
    model,
    feature_data,
    family,
    forecast_date,
    onpromotion,
    show_all=False
):
    """
    Compare predicted sales across stores for one family and date.
    """

    stores = sorted(
        feature_data['store_nbr'].unique().tolist()
    )

    results = []

    for store in stores:

        predicted_sales = make_prediction(
            model=model,
            feature_data=feature_data,
            store_nbr=int(store),
            family=family,
            forecast_date=forecast_date,
            onpromotion=onpromotion
        )

        results.append({
            'store_nbr': int(store),
            'predicted_sales': round(predicted_sales, 4)
        })

    results.sort(
        key=lambda item: item['predicted_sales'],
        reverse=True
    )

    if not show_all:
        results = results[:15]

    return results




def get_all_families_promotion_analysis(
    model,
    feature_data,
    store_nbr,
    forecast_date,
    selected_quantity
):
    """
    Compare baseline and selected-promotion predictions
    for every product family.
    """

    # Get all product families.
    families = sorted(
        feature_data['family'].unique().tolist()
    )

    results = []

    for family in families:

        # Prediction with zero promotion.
        baseline = make_prediction(
            model=model,
            feature_data=feature_data,
            store_nbr=store_nbr,
            family=family,
            forecast_date=forecast_date,
            onpromotion=0
        )

        # Prediction with the selected promotion quantity.
        predicted_sales = make_prediction(
            model=model,
            feature_data=feature_data,
            store_nbr=store_nbr,
            family=family,
            forecast_date=forecast_date,
            onpromotion=selected_quantity
        )

        # Calculate absolute change from baseline.
        sales_change = predicted_sales - baseline

        results.append({
            'family': family,
            'baseline_sales': round(baseline, 4),
            'predicted_sales': round(predicted_sales, 4),
            'sales_change': round(sales_change, 4)
        })

    return results




def get_individual_family_promotion_analysis(
    model,
    feature_data,
    store_nbr,
    family,
    forecast_date,
    selected_quantity
):
    """
    Generate predicted sales for every integer promotion quantity
    from zero through the selected quantity.
    """

    results = []

    # Generate predictions for every promotion quantity.
    for quantity in range(selected_quantity + 1):

        predicted_sales = make_prediction(
            model=model,
            feature_data=feature_data,
            store_nbr=store_nbr,
            family=family,
            forecast_date=forecast_date,
            onpromotion=quantity
        )

        results.append({
            'onpromotion': quantity,
            'predicted_sales': round(predicted_sales, 4)
        })

    return results

