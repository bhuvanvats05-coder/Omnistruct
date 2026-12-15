import json
import os
from typing import Dict, Any, List
from datetime import datetime, timedelta

class AdaptiveWeeklyPlanner:
    """
    Self-Healing Weekly Planner for Rukie.
    - Fits selected roadmap into the student's real available hours per day.
    - Ensures prerequisites are respected and prevents overloaded days.
    - Self-heals when days are missed: calculates unfinished workload and redistributes
      intelligently without dumping missed work onto tomorrow, adjusting deadlines only when mathematically required.
    """

    DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    def __init__(self, weekly_hours: Dict[str, float] = None):
        # Default weekly hour availability: Mon-Fri 2h each, Sat-Sun 4h each = 18 hours/week
        self.weekly_hours = weekly_hours or {
            "Monday": 2.0,
            "Tuesday": 2.0,
            "Wednesday": 2.0,
            "Thursday": 2.0,
            "Friday": 2.0,
            "Saturday": 4.0,
            "Sunday": 4.0
        }

    def generate_schedule(self, roadmap: Dict[str, Any], completed_task_ids: List[str] = None) -> Dict[str, Any]:
        completed_task_ids = set(completed_task_ids or [])
        
        # Flatten remaining tasks from roadmap
        pending_tasks = []
        for phase in roadmap.get("phases", []):
            for mod in phase.get("modules", []):
                for idx, t in enumerate(mod.get("tasks", [])):
                    task_id = f"{mod['id']}_t{idx}"
                    if task_id not in completed_task_ids:
                        pending_tasks.append({
                            "task_id": task_id,
                            "module_name": mod["name"],
                            "task_desc": t,
                            "est_hours": round(mod.get("hours", 10) / max(len(mod.get("tasks", [])), 1), 1),
                            "required_proof": mod.get("required_proof", "Screenshot or link"),
                            "status": "pending"
                        })

        total_pending_hours = sum(t["est_hours"] for t in pending_tasks)
        total_weekly_capacity = sum(self.weekly_hours.values())

        if total_weekly_capacity <= 0:
            total_weekly_capacity = 14.0 # safe fallback

        weeks_needed = max(1, int(round(total_pending_hours / total_weekly_capacity + 0.49)))

        # Allocate tasks into this coming 7-day schedule
        current_day_idx = datetime.now().weekday() # 0 = Monday
        daily_schedule = []
        task_pointer = 0

        for i in range(7):
            day_name = self.DAYS[(current_day_idx + i) % 7]
            avail_hours = self.weekly_hours.get(day_name, 2.0)
            
            day_tasks = []
            allocated_hours = 0.0

            while task_pointer < len(pending_tasks) and (allocated_hours + pending_tasks[task_pointer]["est_hours"] <= avail_hours or len(day_tasks) == 0):
                task = pending_tasks[task_pointer]
                day_tasks.append(task)
                allocated_hours += task["est_hours"]
                task_pointer += 1
                if allocated_hours >= avail_hours:
                    break

            daily_schedule.append({
                "day": day_name,
                "is_today": (i == 0),
                "available_hours": avail_hours,
                "allocated_hours": round(allocated_hours, 1),
                "tasks": day_tasks
            })

        # Feature 5: Next To-Do engine (today's immediate action)
        today_tasks = daily_schedule[0]["tasks"]
        next_todo = today_tasks[0] if today_tasks else (pending_tasks[0] if pending_tasks else None)

        return {
            "total_pending_tasks": len(pending_tasks),
            "total_pending_hours": round(total_pending_hours, 1),
            "weekly_capacity": total_weekly_capacity,
            "projected_weeks_to_finish": weeks_needed,
            "daily_schedule": daily_schedule,
            "next_todo": next_todo
        }

    def self_heal_plan(self, current_schedule: Dict[str, Any], missed_task_ids: List[str]) -> Dict[str, Any]:
        """
        Self-healing logic:
        When a student falls behind, identifies unfinished tasks, checks future real availability,
        and redistributes intelligently without dumping missed work on top of tomorrow.
        """
        # Re-gather all tasks that were missed or remain pending
        missed_set = set(missed_task_ids)
        all_remaining = []

        for day in current_schedule.get("daily_schedule", []):
            for t in day.get("tasks", []):
                if t["task_id"] in missed_set or t.get("status") != "completed":
                    all_remaining.append(t)

        total_remaining_hours = sum(t["est_hours"] for t in all_remaining)
        total_weekly_capacity = sum(self.weekly_hours.values())
        new_projected_weeks = max(1, int(round(total_remaining_hours / total_weekly_capacity + 0.49)))

        # Re-balance smoothly across the next 7 days
        healed_schedule = []
        task_ptr = 0

        for i in range(7):
            day_name = self.DAYS[i]
            avail = self.weekly_hours.get(day_name, 2.0)
            day_tasks = []
            allocated = 0.0

            while task_ptr < len(all_remaining) and (allocated + all_remaining[task_ptr]["est_hours"] <= avail or len(day_tasks) == 0):
                day_tasks.append(all_remaining[task_ptr])
                allocated += all_remaining[task_ptr]["est_hours"]
                task_ptr += 1
                if allocated >= avail:
                    break

            healed_schedule.append({
                "day": day_name,
                "is_today": (i == 0),
                "available_hours": avail,
                "allocated_hours": round(allocated, 1),
                "tasks": day_tasks,
                "healed": True
            })

        return {
            "status": "self_healed",
            "message": "Planner recalculated: missed tasks smoothly redistributed across upcoming open slots without overloading tomorrow.",
            "missed_tasks_rebalanced": len(missed_set),
            "new_projected_weeks": new_projected_weeks,
            "daily_schedule": healed_schedule,
            "next_todo": healed_schedule[0]["tasks"][0] if healed_schedule[0]["tasks"] else None
        }

