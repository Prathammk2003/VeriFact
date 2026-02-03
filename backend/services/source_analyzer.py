"""
Source Analyzer Service
Provides advanced source credibility analysis and trend tracking
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
from .database import get_database_service


class SourceAnalyzer:
    """
    Analyzes news source credibility patterns over time
    Provides trend analysis, comparisons, and reliability scoring
    """
    
    def __init__(self):
        self.db = get_database_service()
    
    def get_source_trend(self, domain: str, days: int = 30) -> Dict:
        """
        Get credibility trend for a source over time
        """
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            
            # Get analyses for this domain over time period
            cutoff = (datetime.now() - timedelta(days=days)).isoformat()
            
            cursor.execute("""
                SELECT 
                    DATE(created_at) as date,
                    AVG(credibility_score) as avg_credibility,
                    AVG(bias_intensity) as avg_bias,
                    COUNT(*) as article_count
                FROM analysis_history
                WHERE source_domain = ? AND created_at >= ?
                GROUP BY DATE(created_at)
                ORDER BY date
            """, (domain, cutoff))
            
            daily_data = [dict(row) for row in cursor.fetchall()]
            
            if not daily_data:
                return {
                    "domain": domain,
                    "trend": "no_data",
                    "message": f"No data found for {domain} in the last {days} days",
                    "data_points": []
                }
            
            # Calculate trend
            if len(daily_data) >= 2:
                first_half = daily_data[:len(daily_data)//2]
                second_half = daily_data[len(daily_data)//2:]
                
                first_avg = sum(d["avg_credibility"] for d in first_half) / len(first_half)
                second_avg = sum(d["avg_credibility"] for d in second_half) / len(second_half)
                
                change = second_avg - first_avg
                
                if change > 5:
                    trend = "improving"
                elif change < -5:
                    trend = "declining"
                else:
                    trend = "stable"
            else:
                trend = "insufficient_data"
                change = 0
            
            # Get overall stats
            cursor.execute("""
                SELECT * FROM source_stats WHERE domain = ?
            """, (domain,))
            stats = cursor.fetchone()
            
            return {
                "domain": domain,
                "trend": trend,
                "trend_change": round(change, 2) if len(daily_data) >= 2 else None,
                "period_days": days,
                "data_points": daily_data,
                "overall_stats": dict(stats) if stats else None
            }
    
    def compare_sources(self, domains: List[str]) -> Dict:
        """
        Compare multiple news sources side by side
        """
        comparisons = []
        
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            
            for domain in domains[:10]:  # Limit to 10 sources
                cursor.execute("""
                    SELECT * FROM source_stats WHERE domain = ?
                """, (domain,))
                
                stats = cursor.fetchone()
                if stats:
                    stats_dict = dict(stats)
                    
                    # Calculate reliability score (0-100)
                    reliability = self._calculate_reliability(stats_dict)
                    
                    # Determine predominant bias
                    biases = {
                        "left": stats_dict.get("bias_left_count", 0),
                        "center": stats_dict.get("bias_center_count", 0),
                        "right": stats_dict.get("bias_right_count", 0)
                    }
                    predominant = max(biases, key=biases.get)
                    
                    comparisons.append({
                        "domain": domain,
                        "total_analyses": stats_dict.get("total_analyses", 0),
                        "avg_credibility": round(stats_dict.get("avg_credibility", 0), 1),
                        "avg_bias_intensity": round(stats_dict.get("avg_bias_intensity", 0), 1),
                        "predominant_bias": predominant,
                        "reliability_score": reliability,
                        "last_analyzed": stats_dict.get("last_analyzed")
                    })
                else:
                    comparisons.append({
                        "domain": domain,
                        "error": "No data available for this source"
                    })
        
        # Sort by reliability score
        comparisons.sort(key=lambda x: x.get("reliability_score", 0), reverse=True)
        
        return {
            "sources_compared": len(comparisons),
            "comparisons": comparisons,
            "ranking": [c["domain"] for c in comparisons if "reliability_score" in c]
        }
    
    def _calculate_reliability(self, stats: Dict) -> int:
        """
        Calculate overall reliability score for a source
        Based on credibility, consistency, and sample size
        """
        # Base score from average credibility (0-70 points)
        credibility_score = stats.get("avg_credibility", 50) * 0.7
        
        # Bonus for low bias intensity (0-15 points)
        bias_intensity = stats.get("avg_bias_intensity", 50)
        bias_bonus = max(0, (100 - bias_intensity) * 0.15)
        
        # Bonus for neutral bias predominance (0-10 points)
        center_count = stats.get("bias_center_count", 0)
        total = stats.get("total_analyses", 1)
        neutrality_ratio = center_count / total if total > 0 else 0
        neutrality_bonus = neutrality_ratio * 10
        
        # Sample size confidence (0-5 points)
        sample_bonus = min(5, stats.get("total_analyses", 0) * 0.5)
        
        total_score = credibility_score + bias_bonus + neutrality_bonus + sample_bonus
        return min(100, max(0, round(total_score)))
    
    def get_leaderboard(self, sort_by: str = "reliability", limit: int = 20) -> Dict:
        """
        Get source leaderboard sorted by different criteria
        """
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM source_stats
                WHERE total_analyses >= 1
                ORDER BY total_analyses DESC
                LIMIT ?
            """, (limit * 2,))  # Get extra for filtering
            
            sources = []
            for row in cursor.fetchall():
                stats = dict(row)
                reliability = self._calculate_reliability(stats)
                
                biases = {
                    "left": stats.get("bias_left_count", 0),
                    "center": stats.get("bias_center_count", 0),
                    "right": stats.get("bias_right_count", 0)
                }
                
                sources.append({
                    "domain": stats["domain"],
                    "total_analyses": stats["total_analyses"],
                    "avg_credibility": round(stats.get("avg_credibility", 0), 1),
                    "reliability_score": reliability,
                    "predominant_bias": max(biases, key=biases.get),
                    "last_analyzed": stats.get("last_analyzed")
                })
        
        # Sort based on criteria
        if sort_by == "reliability":
            sources.sort(key=lambda x: x["reliability_score"], reverse=True)
        elif sort_by == "credibility":
            sources.sort(key=lambda x: x["avg_credibility"], reverse=True)
        elif sort_by == "recent":
            sources.sort(key=lambda x: x["last_analyzed"] or "", reverse=True)
        elif sort_by == "analyzed":
            sources.sort(key=lambda x: x["total_analyses"], reverse=True)
        
        return {
            "sort_by": sort_by,
            "total_sources": len(sources),
            "sources": sources[:limit]
        }
    
    def detect_anomalies(self, domain: str) -> Dict:
        """
        Detect unusual patterns in a source's credibility
        """
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            
            # Get recent articles
            cursor.execute("""
                SELECT credibility_score, bias_direction, created_at
                FROM analysis_history
                WHERE source_domain = ?
                ORDER BY created_at DESC
                LIMIT 20
            """, (domain,))
            
            articles = [dict(row) for row in cursor.fetchall()]
            
            if len(articles) < 5:
                return {
                    "domain": domain,
                    "anomalies_detected": False,
                    "message": "Insufficient data for anomaly detection"
                }
            
            # Calculate statistics
            scores = [a["credibility_score"] for a in articles]
            avg = sum(scores) / len(scores)
            variance = sum((s - avg) ** 2 for s in scores) / len(scores)
            std_dev = variance ** 0.5
            
            anomalies = []
            
            # Check for sudden drops
            for i, article in enumerate(articles[:-1]):
                next_article = articles[i + 1]
                if article["credibility_score"] - next_article["credibility_score"] > 30:
                    anomalies.append({
                        "type": "sudden_drop",
                        "date": article["created_at"],
                        "from_score": article["credibility_score"],
                        "to_score": next_article["credibility_score"]
                    })
            
            # Check for high variance
            if std_dev > 20:
                anomalies.append({
                    "type": "high_variance",
                    "standard_deviation": round(std_dev, 2),
                    "message": "Credibility scores vary significantly"
                })
            
            return {
                "domain": domain,
                "anomalies_detected": len(anomalies) > 0,
                "anomaly_count": len(anomalies),
                "anomalies": anomalies,
                "statistics": {
                    "mean_credibility": round(avg, 1),
                    "std_deviation": round(std_dev, 1),
                    "sample_size": len(articles)
                }
            }


# Singleton instance
_source_analyzer = None

def get_source_analyzer() -> SourceAnalyzer:
    """Get or create source analyzer instance"""
    global _source_analyzer
    if _source_analyzer is None:
        _source_analyzer = SourceAnalyzer()
    return _source_analyzer
