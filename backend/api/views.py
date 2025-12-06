from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import pandas as pd
import os
from django.conf import settings

# sample path inside the app - we'll download sample xlsx there
SAMPLE_XLSX = os.path.join(settings.BASE_DIR, 'api', 'sample_data', 'realestate_sample.xlsx')

class AnalyzeView(APIView):
    """
    POST: Accepts 'query' (string) and optional file upload 'file'.
    Returns a JSON with:
      - summary (mocked text)
      - chart: {'years':[], 'price':[], 'demand':[]}
      - table: list of rows (dicts)
    """

    def post(self, request, format=None):
        query = request.data.get('query', '')
        upload = request.FILES.get('file')

        # Load the dataframe
        try:
            if upload:
                df = pd.read_excel(upload)
            else:
                df = pd.read_excel(SAMPLE_XLSX)
        except Exception as e:
            return Response({'error': 'Could not read Excel file', 'details': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Normalize column names
        df.columns = [str(c).strip().lower() for c in df.columns]

        # Basic filter by area column
        if 'area' not in df.columns:
            # try synonyms
            for alt in ['locality', 'location', 'area_name']:
                if alt in df.columns:
                    df = df.rename(columns={alt: 'area'})
                    break

        if query:
            q = query.strip().lower()
            mask = df['final location'].astype(str).str.lower().str.contains(q)
            filtered = df[mask]
        else:
            filtered = df.copy()

        # fallback token match if none found
        if filtered.empty and query:
            token = query.strip().split()[0].lower()
            mask = df['final location'].astype(str).str.lower().str.contains(token)
            filtered = df[mask]

        # Choose "working" dataset for charts (fallback to whole df)
        working = filtered.copy() if not filtered.empty else df.copy()

        # Ensure numeric fields exist
        if 'year' in working.columns:
            working['year'] = pd.to_numeric(working['year'], errors='coerce')

        # Prepare chart: average price & demand per year if present
        aggs = {}
        if 'price' in working.columns:
            aggs['price'] = 'mean'
        if 'demand' in working.columns:
            aggs['demand'] = 'mean'

        # If no price/demand columns exist, try to guess using other column names:
        if not aggs:
            for col in working.columns:
                if 'price' in col:
                    aggs['price'] = 'mean'
                if 'demand' in col:
                    aggs['demand'] = 'mean'

        if 'year' in working.columns and aggs:
            chart_df = working.groupby('year').agg(aggs).reset_index()
            chart_df = chart_df.dropna(subset=['year']).sort_values('year')
            years = chart_df['year'].astype(int).astype(str).tolist()
            price_series = chart_df['price'].round(2).fillna(0).tolist() if 'price' in chart_df.columns else []
            demand_series = chart_df['demand'].round(2).fillna(0).tolist() if 'demand' in chart_df.columns else []
        else:
            years, price_series, demand_series = [], [], []

        # Mocked summary
        area_name = query.strip() if query else 'the dataset'
        summary_parts = [f"Analysis for **{area_name}**."]
        if 'price' in working.columns:
            avg_price = working['price'].mean()
            if not pd.isna(avg_price):
                summary_parts.append(f"Average price: {avg_price:,.2f}.")
        if 'demand' in working.columns:
            avg_dem = working['demand'].mean()
            if not pd.isna(avg_dem):
                summary_parts.append(f"Average demand: {avg_dem:,.2f}.")

        if len(price_series) >= 2:
            if price_series[-1] > price_series[0]:
                summary_parts.append('Price trend: increasing.')
            elif price_series[-1] < price_series[0]:
                summary_parts.append('Price trend: decreasing.')
            else:
                summary_parts.append('Price trend: stable.')

        summary = ' '.join(summary_parts)

        # Table: convert to records, limit to 500 rows
        table_records = filtered.head(500).fillna('').to_dict(orient='records')

        return Response({
            'summary': summary,
            'chart': {'years': years, 'price': price_series, 'demand': demand_series},
            'table': table_records
        }, status=status.HTTP_200_OK)
