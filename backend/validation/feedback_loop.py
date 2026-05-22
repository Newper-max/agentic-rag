from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import os

class FeedbackType(Enum):
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    CORRECTION = "correction"
    CLARIFICATION = "clarification"
    RATING = "rating"

@dataclass
class Feedback:
    feedback_id: str
    query: str
    answer: str
    feedback_type: FeedbackType
    content: str
    rating: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

class FeedbackLoop:
    def __init__(self, storage_path: str = "feedback_data.json"):
        self.storage_path = storage_path
        self.feedback_history: List[Feedback] = []
        self.load_feedback()
    
    def load_feedback(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.feedback_history = [
                        Feedback(**item) for item in data
                    ]
            except Exception as e:
                print(f"加载反馈历史失败: {e}")
    
    def save_feedback(self):
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                data = [
                    {
                        "feedback_id": fb.feedback_id,
                        "query": fb.query,
                        "answer": fb.answer,
                        "feedback_type": fb.feedback_type.value,
                        "content": fb.content,
                        "rating": fb.rating,
                        "timestamp": fb.timestamp
                    }
                    for fb in self.feedback_history
                ]
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存反馈失败: {e}")
    
    def add_feedback(
        self,
        query: str,
        answer: str,
        feedback_type: FeedbackType,
        content: str = "",
        rating: int = None
    ) -> Feedback:
        import uuid
        feedback = Feedback(
            feedback_id=str(uuid.uuid4()),
            query=query,
            answer=answer,
            feedback_type=feedback_type,
            content=content,
            rating=rating
        )
        
        self.feedback_history.append(feedback)
        self.save_feedback()
        
        return feedback
    
    def get_recent_feedback(self, limit: int = 10) -> List[Feedback]:
        return self.feedback_history[-limit:]
    
    def get_negative_feedback(self, limit: int = 10) -> List[Feedback]:
        return [
            fb for fb in self.feedback_history
            if fb.feedback_type in [FeedbackType.THUMBS_DOWN, FeedbackType.CORRECTION]
        ][-limit:]
    
    def get_average_rating(self) -> float:
        rated_feedback = [fb for fb in self.feedback_history if fb.rating is not None]
        if not rated_feedback:
            return 0.0
        return sum(fb.rating for fb in rated_feedback) / len(rated_feedback)
    
    def analyze_patterns(self) -> Dict[str, Any]:
        if not self.feedback_history:
            return {
                "total_feedback": 0,
                "positive_ratio": 0.0,
                "average_rating": 0.0,
                "common_issues": []
            }
        
        thumbs_up = sum(1 for fb in self.feedback_history if fb.feedback_type == FeedbackType.THUMBS_UP)
        thumbs_down = sum(1 for fb in self.feedback_history if fb.feedback_type == FeedbackType.THUMBS_DOWN)
        corrections = sum(1 for fb in self.feedback_history if fb.feedback_type == FeedbackType.CORRECTION)
        
        common_issues = []
        if thumbs_down > 0:
            common_issues.append(f"负面反馈: {thumbs_down}条")
        if corrections > 0:
            common_issues.append(f"修正请求: {corrections}条")
        
        return {
            "total_feedback": len(self.feedback_history),
            "positive_count": thumbs_up,
            "negative_count": thumbs_down,
            "correction_count": corrections,
            "positive_ratio": thumbs_up / max(len(self.feedback_history), 1),
            "average_rating": self.get_average_rating(),
            "common_issues": common_issues,
            "last_feedback_time": self.feedback_history[-1].timestamp if self.feedback_history else None
        }
    
    def get_improvement_suggestions(self) -> List[str]:
        analysis = self.analyze_patterns()
        suggestions = []
        
        if analysis["positive_ratio"] < 0.5:
            suggestions.append("负面反馈较多，需要改进回答质量")
        
        if analysis["correction_count"] > 3:
            suggestions.append("修正请求频繁，需要检查事实准确性")
        
        if analysis["average_rating"] < 3.0 and analysis["average_rating"] > 0:
            suggestions.append("评分偏低，需要提升回答质量")
        
        negative_feedback = self.get_negative_feedback(5)
        if negative_feedback:
            recent_issues = [fb.content for fb in negative_feedback if fb.content]
            if recent_issues:
                suggestions.append(f"最近的反馈问题：{recent_issues[0][:50]}")
        
        if not suggestions:
            suggestions.append("系统运行良好，继续保持")
        
        return suggestions
    
    def clear_old_feedback(self, days: int = 30):
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        self.feedback_history = [
            fb for fb in self.feedback_history
            if datetime.fromisoformat(fb.timestamp) > cutoff_date
        ]
        self.save_feedback()
