/**
 * TypeScript interfaces for dashboard data models
 */

export interface SQLEvent {
  event_id: string;
  event_type: string;
  query_hash: string;
  database_name: string;
  timestamp: string; // ISO date string
  raw_metrics: Record<string, any>;
  anomaly_type: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  details: Record<string, any>;
  fingerprint: string;
  embedding?: number[];
  recommendation?: Recommendation;
}

export interface Recommendation {
  event_id: string;
  recommendation_type: string;
  description: string;
  sql_script?: string;
  estimated_impact: 'High' | 'Medium' | 'Low';
  confidence_score: number;
  root_cause: string;
}

export interface CausalNode {
  id: string;
  event_id: string;
  event_type: string;
  timestamp: string;
  severity: 'critical' | 'medium' | 'high' | 'low';
}

export interface CausalEdge {
  source: string;
  target: string;
  relationship_type: string;
}

export interface CausalGraphData {
  nodes: CausalNode[];
  edges: CausalEdge[];
}

export interface SummaryStats {
  total_anomalies: number;
  critical_count: number;
  high_count: number;
  medium_count: number;
  low_count: number;
  cache_hit_rate: number;
  resolution_rate: number;
  avg_claude_latency: number;
}

export interface TrendDataPoint {
  timestamp: string;
  event_type: string;
  count: number;
}

export interface TopQuery {
  query_hash: string;
  frequency: number;
  database_name: string;
}

export interface WebSocketMessage {
  type: string;
  data: any;
}