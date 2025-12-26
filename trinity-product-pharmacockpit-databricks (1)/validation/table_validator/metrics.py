class MetricGenerator:
    @staticmethod
    def count() -> str:
        return f"COUNT(*) as row_count"

    @staticmethod
    def distinct_count(field_name: str) -> str:
        return f"COUNT(DISTINCT {field_name}) as distinct_{field_name}"

    @staticmethod
    def null_count(field_name: str) -> str:
        return f"COUNT(CASE WHEN {field_name} IS NULL THEN 1 END) as null_{field_name}"

    @staticmethod
    def min(field_name: str) -> str:
        return f"MIN({field_name}) as min_{field_name}"

    @staticmethod
    def max(field_name: str) -> str:
        return f"MAX({field_name}) as max_{field_name}"

    @staticmethod
    def sum(field_name: str) -> str:
        return f"SUM({field_name}) as sum_{field_name}"

    @staticmethod
    def avg(field_name: str) -> str:
        return f"AVG({field_name}) as avg_{field_name}"

    @staticmethod
    def length_stats(field_name: str) -> str:
        return f"""
            MIN(LENGTH({field_name})) as min_length_{field_name},
            MAX(LENGTH({field_name})) as max_length_{field_name},
            AVG(LENGTH({field_name})) as avg_length_{field_name}
        """

    @staticmethod
    def true_count(field_name: str) -> str:
        return f"SUM(CASE WHEN {field_name} = TRUE THEN 1 ELSE 0 END) as true_count_{field_name}"

    @staticmethod
    def false_count(field_name: str) -> str:
        return f"SUM(CASE WHEN {field_name} = FALSE THEN 1 ELSE 0 END) as false_count_{field_name}"
