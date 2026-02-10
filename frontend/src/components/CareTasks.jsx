import { useState } from 'react'
import { motion } from 'framer-motion'
import { Sun, Calendar, Leaf as LeafIcon, CloudRain, Lightbulb, CheckCircle2 } from 'lucide-react'

const CareTasks = ({ tasks }) => {
  const [checkedTasks, setCheckedTasks] = useState({})

  if (!tasks) return null

  const { daily_tasks, weekly_tasks, monthly_tasks, seasonal_tasks } = tasks

  const toggleTask = (sectionId, index) => {
    const key = `${sectionId}-${index}`
    setCheckedTasks(prev => ({ ...prev, [key]: !prev[key] }))
  }

  const totalTasks = (daily_tasks?.length || 0) + (weekly_tasks?.length || 0) +
    (monthly_tasks?.length || 0) + (seasonal_tasks?.length || 0)
  const completedCount = Object.values(checkedTasks).filter(Boolean).length

  const TaskSection = ({ title, taskList, icon: Icon, sectionId, gradient, iconColor }) => {
    if (!taskList || taskList.length === 0) return null

    return (
      <div className="space-y-3">
        <div className="section-header">
          <div className="section-icon" style={{ background: gradient }}>
            <Icon size={16} style={{ color: iconColor }} />
          </div>
          <h4 className="text-sm font-semibold text-earth-900 m-0">{title}</h4>
          <span className="badge badge-neutral text-xs ml-auto">{taskList.length}</span>
        </div>

        <div className="space-y-2">
          {taskList.map((task, index) => {
            const key = `${sectionId}-${index}`
            const isChecked = checkedTasks[key]
            return (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.05 * index }}
                className="task-item"
                style={{ opacity: isChecked ? 0.6 : 1 }}
              >
                <input
                  type="checkbox"
                  className="checkbox-custom"
                  checked={isChecked || false}
                  onChange={() => toggleTask(sectionId, index)}
                />
                <div className="flex-1 min-w-0">
                  <p className={`text-sm m-0 ${isChecked ? 'line-through text-earth-400' : 'text-earth-700'}`}>
                    {task.task}
                  </p>
                  <div className="flex items-center gap-2 mt-1.5">
                    <span className="text-xs text-earth-500 capitalize">
                      {task.category.replace('_', ' ')}
                    </span>
                    <span className="text-earth-300">|</span>
                    <span className={`text-xs font-medium capitalize ${
                      task.priority === 'high' ? 'text-red-600' :
                      task.priority === 'medium' ? 'text-amber-600' :
                      'text-blue-600'
                    }`}>
                      {task.priority}
                    </span>
                  </div>
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Progress Header */}
      <div className="flex items-center justify-between p-4 rounded-2xl"
        style={{ background: 'linear-gradient(135deg, #ecfdf5, rgba(209,250,229,0.3))', border: '1px solid #a7f3d0' }}>
        <div className="flex items-center gap-3">
          <CheckCircle2 size={20} className="text-primary-600" />
          <div>
            <p className="text-sm font-semibold text-earth-800 m-0">Care Checklist</p>
            <p className="text-xs text-earth-500 m-0">Check off tasks as you complete them</p>
          </div>
        </div>
        <div className="text-right">
          <p className="text-lg font-bold text-primary-600 m-0">{completedCount}/{totalTasks}</p>
          <p className="text-xs text-earth-500 m-0">completed</p>
        </div>
      </div>

      <TaskSection
        title="Daily Tasks"
        taskList={daily_tasks}
        icon={Sun}
        sectionId="daily"
        gradient="linear-gradient(135deg, #fef2f2, #fee2e2)"
        iconColor="#dc2626"
      />

      <TaskSection
        title="Weekly Tasks"
        taskList={weekly_tasks}
        icon={CloudRain}
        sectionId="weekly"
        gradient="linear-gradient(135deg, #fffbeb, #fef3c7)"
        iconColor="#d97706"
      />

      <TaskSection
        title="Monthly Tasks"
        taskList={monthly_tasks}
        icon={Calendar}
        sectionId="monthly"
        gradient="linear-gradient(135deg, #eff6ff, #dbeafe)"
        iconColor="#2563eb"
      />

      <TaskSection
        title="Seasonal Tasks"
        taskList={seasonal_tasks}
        icon={LeafIcon}
        sectionId="seasonal"
        gradient="linear-gradient(135deg, #ecfdf5, #d1fae5)"
        iconColor="#059669"
      />

      {/* Pro Tip */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.4 }}
        className="info-box info-box-primary flex items-start gap-3"
      >
        <Lightbulb size={16} className="mt-0.5 flex-shrink-0" />
        <p className="text-sm m-0">
          <strong>Pro Tip:</strong> Set calendar reminders for these tasks. Regular maintenance prevents disease and promotes healthy growth.
        </p>
      </motion.div>
    </div>
  )
}

export default CareTasks
