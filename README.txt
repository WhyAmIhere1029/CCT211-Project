Project and Course Deadline Planner

CCT211H5 F — Project 2

Authors: Arman Harutyunyan (1009881647), Daniel Huller (1008912483)

How to run
- Simply execute 'linkingScreens.py'
- 'data.db' is created automatically on first run, and can be deleted to reset tasks

Features
- Add/edit/delete tasks with due date and course
- Toggle complete/incomplete
- Manage courses (deleting one unassigns its tasks instead of deleting all the tasks)
- Filter by status, course, and search
- Upcoming view sorted by due date
- CSV export

Design notes
- Task code uses 'Course'/'CourseDB' classes, course can be assigned to task after its created
- Upcoming is read-only and ignores filters by design
- Data persists in 'data.db'

Cut from the original proposal
- Tags. tasks already carry a course and status. many-to-many tags were scoped out to prioritize the promised vertical slice
- Separate Project / Reading entities. treated everything as a task with a course, since the proposal's entities share the same shape
- Calendar view, Custom styling. we labeled them as optional in the proposal, and we ended up not doing them to deliver core features