import statistics

class HealthScorer:
    def __init__(self):
        # Tunable Weights for the metrics
        self.weights = {
            "rtt": 0.3,
            "throughput": 0.4,
            "loss": 0.2,
            "jitter": 0.1
        }

        # Updated normalization ranges as per specification
        self.max_values = {
            "rtt": 800,       # 800 ms
            "throughput": 200, # 200 Mbps
            "loss": 30,       # 30%
            "jitter": 200     # 200 ms
        }
        self.min_values = {
            "rtt": 10,        # 10 ms
            "throughput": 0,  # 0 Mbps
            "loss": 0,        # 0%
            "jitter": 0       # 0 ms
        }
        # Define lower is better
        self.lower_is_better = {"rtt", "loss", "jitter"}

        # EWMA parameters
        self.ewma_alpha = 0.2  # Smoothing factor (0 < alpha <= 1). Higher alpha discounts older observations faster.
        self.ewma_values = {
            "rtt": None,
            "throughput": None,
            "loss": None,
            "jitter": None
        }

    def _normalize(self, value: float, metric: str) -> float:
        # Normalize a single metric value to a 0-1 scale.
        min_val = self.min_values.get(metric, 0)
        max_val = self.max_values.get(metric, 1)

        if max_val == min_val:
            return 0.5 # Avoid division by zero

        normalized = (value - min_val) / (max_val - min_val)
        clamped = max(0.0, min(1.0, normalized))

        # Invert score for lower is better
        if metric in self.lower_is_better:
            return 1.0 - clamped

        return clamped

    def _update_ewma(self, current_value: float, metric: str):
        if self.ewma_values[metric] is None:
            self.ewma_values[metric] = current_value
        else:
            self.ewma_values[metric] = (
                self.ewma_alpha * current_value +
                (1 - self.ewma_alpha) * self.ewma_values[metric]
            )

    def compute_score_simple(self, samples: list[dict]) -> float:
        """
        Computes an overall health score based on aggregated samples using a simple weighted sum.
        """
        if not samples:
            return 0.0

        # Aggregate metrics from samples
        rtts = [s.get("rtt") for s in samples if "rtt" in s]
        throughputs = [s.get("throughput") for s in samples if "throughput" in s]
        losses = [s.get("loss") for s in samples if "loss" in s]
        jitters = [s.get("jitter") for s in samples if "jitter" in s]

        # Calculate averages
        avg_rtt = statistics.mean(rtts) if rtts else 0
        avg_throughput = statistics.mean(throughputs) if throughputs else 0
        avg_loss = statistics.mean(losses) if losses else 0
        avg_jitter = statistics.mean(jitters) if jitters else 0

        # Normalize metrics
        norm_rtt = self._normalize(avg_rtt, "rtt")
        norm_throughput = self._normalize(avg_throughput, "throughput")
        norm_loss = self._normalize(avg_loss, "loss")
        norm_jitter = self._normalize(avg_jitter, "jitter")

        # Normalized metrics + weights
        total_score = (
            self.weights["rtt"] * norm_rtt +
            self.weights["throughput"] * norm_throughput +
            self.weights["loss"] * norm_loss +
            self.weights["jitter"] * norm_jitter
        )

        # Sum of weights should ideally be 1
        sum_of_weights = sum(self.weights.values())
        if sum_of_weights > 0:
            total_score /= sum_of_weights

        return round(total_score, 2)

    def compute_score_ewma(self, samples: list[dict]) -> float:
        """
        Computes an overall health score using EWMA for each metric.
        This provides a more trend-aware score.
        """
        if not samples:
            # If no new samples, use previous EWMA values if available, otherwise return 0.0
            if all(v is not None for v in self.ewma_values.values()):
                # If EWMA values exist, compute score from them without updating them
                pass # Fall through to normalization and scoring
            else:
                return 0.0

        # Aggregate current metrics from samples
        rtts = [s.get("rtt") for s in samples if "rtt" in s]
        throughputs = [s.get("throughput") for s in samples if "throughput" in s]
        losses = [s.get("loss") for s in samples if "loss" in s]
        jitters = [s.get("jitter") for s in samples if "jitter" in s]

        # Calculate current averages (or last values if only one sample)
        current_rtt = statistics.mean(rtts) if rtts else (self.ewma_values["rtt"] if self.ewma_values["rtt"] is not None else 0)
        current_throughput = statistics.mean(throughputs) if throughputs else (self.ewma_values["throughput"] if self.ewma_values["throughput"] is not None else 0)
        current_loss = statistics.mean(losses) if losses else (self.ewma_values["loss"] if self.ewma_values["loss"] is not None else 0)
        current_jitter = statistics.mean(jitters) if jitters else (self.ewma_values["jitter"] if self.ewma_values["jitter"] is not None else 0)

        # Update EWMA for each metric
        self._update_ewma(current_rtt, "rtt")
        self._update_ewma(current_throughput, "throughput")
        self._update_ewma(current_loss, "loss")
        self._update_ewma(current_jitter, "jitter")

        # Normalize EWMA values
        norm_rtt = self._normalize(self.ewma_values["rtt"], "rtt")
        norm_throughput = self._normalize(self.ewma_values["throughput"], "throughput")
        norm_loss = self._normalize(self.ewma_values["loss"], "loss")
        norm_jitter = self._normalize(self.ewma_values["jitter"], "jitter")

        # Normalized EWMA metrics + weights
        total_score = (
            self.weights["rtt"] * norm_rtt +
            self.weights["throughput"] * norm_throughput +
            self.weights["loss"] * norm_loss +
            self.weights["jitter"] * norm_jitter
        )

        sum_of_weights = sum(self.weights.values())
        if sum_of_weights > 0:
            total_score /= sum_of_weights

        return round(total_score, 2)