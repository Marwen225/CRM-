"""
Module d'analyse avancée CRM avec prédictions ML
"""

import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import pandas as pd


class ChurnPredictor:
    """Prédicteur de churn client utilisant Random Forest"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.features = ['interaction_count', 'lifetime_value', 'days_since_interaction']
        self.trained = False
    
    def prepare_features(self, customer_health, interactions, customers):
        """Prépare les features pour le modèle"""
        features_df = customer_health[['customer_id', 'interaction_count', 'lifetime_value', 'health_score']].copy()
        
        # Ajouter les jours depuis la dernière interaction
        last_interaction = interactions.groupby('customer_id')['interaction_date'].max()
        features_df = features_df.merge(
            last_interaction.to_frame('last_interaction_date'),
            left_on='customer_id',
            right_index=True,
            how='left'
        )
        
        features_df['days_since_interaction'] = (
            pd.Timestamp.now() - features_df['last_interaction_date']
        ).dt.days.fillna(999)
        
        return features_df
    
    def train(self, features_df):
        """Entraîne le modèle de prédiction"""
        X = features_df[self.features].fillna(0)
        # Créer un target: churn = health_score < 30
        y = (features_df['health_score'] < 30).astype(int)
        
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.trained = True
        
        return self
    
    def predict(self, features_df):
        """Prédit la probabilité de churn"""
        if not self.trained:
            self.train(features_df)
        
        X = features_df[self.features].fillna(0)
        X_scaled = self.scaler.transform(X)
        churn_prob = self.model.predict_proba(X_scaled)[:, 1]
        
        return churn_prob
    
    def get_feature_importance(self):
        """Retourne l'importance des features"""
        return dict(zip(self.features, self.model.feature_importances_))


class RevenueForecast:
    """Classe pour les prévisions de revenue avancées"""
    
    @staticmethod
    def forecast_with_trend(historical_values, periods=6, growth_rate=0.05):
        """Prévisions avec tendance"""
        avg_val = np.mean(historical_values) if len(historical_values) > 0 else 0
        forecast = []
        
        for i in range(periods):
            trend = avg_val * (1 + growth_rate) ** i
            noise = np.random.normal(0, avg_val * 0.1)
            forecast.append(max(0, trend + noise))
        
        return np.array(forecast)
    
    @staticmethod
    def calculate_confidence_intervals(forecast, confidence=0.95):
        """Calcule les intervalles de confiance"""
        std_error = np.std(forecast) * 0.1
        margin = 1.96 * std_error  # 95% confidence
        
        upper = forecast + margin
        lower = np.maximum(forecast - margin, 0)
        
        return lower, upper


class SalesAnalytics:
    """Analyse avancée du pipeline commercial"""
    
    @staticmethod
    def calculate_sales_velocity(opportunities):
        """Calcule la vélocité de vente (deals/semaine)"""
        recent_deals = opportunities[
            (opportunities['stage'] == 'Closed Won') &
            (opportunities['close_date'] > pd.Timestamp.now() - pd.Timedelta(days=90))
        ]
        
        weeks = 90 / 7
        velocity = len(recent_deals) / weeks if weeks > 0 else 0
        
        return velocity
    
    @staticmethod
    def identify_stalled_deals(opportunities, days_threshold=30):
        """Identifie les deals bloqués"""
        opportunities_copy = opportunities.copy()
        opportunities_copy['days_in_stage'] = (
            pd.Timestamp.now() - opportunities_copy['created_date']
        ).dt.days
        
        stalled = opportunities_copy[
            (opportunities_copy['days_in_stage'] > days_threshold) &
            (opportunities_copy['stage'] != 'Closed Won') &
            (opportunities_copy['stage'] != 'Closed Lost')
        ]
        
        return stalled
    
    @staticmethod
    def calculate_deal_size_distribution(opportunities):
        """Analyse de la distribution des tailles de deals"""
        mean_deal = opportunities['deal_value'].mean()
        median_deal = opportunities['deal_value'].median()
        std_deal = opportunities['deal_value'].std()
        
        return {
            'mean': mean_deal,
            'median': median_deal,
            'std': std_deal,
            'coefficient_of_variation': std_deal / mean_deal if mean_deal > 0 else 0
        }


class CustomerInsights:
    """Insights clients avancées"""
    
    @staticmethod
    def calculate_nps_score(interactions):
        """Calcule un score NPS approximé basé sur les outcomes"""
        if len(interactions) == 0:
            return 0
        
        positive = (interactions['outcome'] == 'Positive').sum()
        negative = (interactions['outcome'] == 'Negative').sum()
        
        total = len(interactions)
        promoters = (positive / total) * 100
        detractors = (negative / total) * 100
        
        nps = promoters - detractors
        return max(-100, min(100, nps))
    
    @staticmethod
    def identify_upsell_opportunities(customers, interactions, opportunities):
        """Identifie les clients avec potentiel upsell"""
        customer_value = customers.groupby('customer_id')['lifetime_value'].mean()
        customer_interaction = interactions.groupby('customer_id').size()
        customer_deals = opportunities[opportunities['stage'] == 'Closed Won'].groupby('customer_id').size()
        
        upsell_candidates = pd.DataFrame({
            'customer_id': customer_value.index,
            'lifetime_value': customer_value.values,
            'interaction_frequency': customer_interaction.reindex(customer_value.index, fill_value=0).values,
            'closed_deals': customer_deals.reindex(customer_value.index, fill_value=0).values
        })
        
        # Clients avec interaction élevée et potentiel d'upsell
        upsell_candidates['upsell_score'] = (
            (upsell_candidates['lifetime_value'] / upsell_candidates['lifetime_value'].max()) * 0.4 +
            (upsell_candidates['interaction_frequency'] / upsell_candidates['interaction_frequency'].max()) * 0.4 +
            (upsell_candidates['closed_deals'] / max(upsell_candidates['closed_deals'].max(), 1)) * 0.2
        )
        
        return upsell_candidates.sort_values('upsell_score', ascending=False)
