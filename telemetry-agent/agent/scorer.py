import statistics

class HealthScorer:
    def __init__(self):
        #Tunable Weights for the metrics
        self.weights = {
            "rtt": 0.3,
            "throughput": 0.4,
            "loss": 0.2,
            "jitter": 0.1
        }

        #example vales for normalization (Max/Min)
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
        self.lower_is_better = {"rtt","loss","jitter"}

    def _normalize(self, value: float, metric: str) -> float:
        # Normalize a single metric value to a 0-1 scale.
        min_val = self.min_values.get(metric, 0)
        max_val = self.max_values.get(metric, 1)

        if max_val == min_val:
            return 0.5 #Avoid division by zero

        normalized = (value - min_val) / (max_val - min_val)
        clamped = max(0.0, min(1.0, normalized))

        #Invert score for lower is better 
        if metric in self.lower_is_better:
            return 1.0 - clamped

        return clamped

    def compute_score(self, samples: list[dict]) -> float:
        # Computes an overall health score based on aggregated samples.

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

        # Normalize total score 0-1
        # Sum of weights should ideally be 1
        sum_of_weights = sum(self.weights.values())
        if sum_of_weights > 0:
            total_score /= sum_of_weights

        return round(total_score, 2)


