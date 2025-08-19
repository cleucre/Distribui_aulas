# Sistema de Alocação de Aulas

## Overview

This is a web-based school class allocation management system built with Flask. The application helps schools manage teachers, subjects (disciplines), classes (turmas), and efficiently allocate teachers to specific subjects for each class. It features a visual allocation table, comprehensive reporting capabilities, and a complete CRUD interface for all entities. The system is designed to run locally via web browser and can be packaged for distribution.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Flask for server-side rendering
- **UI Framework**: Bootstrap 5 with dark theme support for responsive design
- **Icons**: Font Awesome 6.0 for consistent iconography
- **Client-side Interactivity**: Vanilla JavaScript for form handling and dynamic interactions
- **Layout**: Base template inheritance pattern with modular components

### Backend Architecture
- **Web Framework**: Flask with minimal dependencies approach
- **Application Structure**: Single-file application (app.py) with clear route organization
- **Data Layer**: Custom DataManager class handling all data operations
- **Session Management**: Flask sessions with configurable secret key
- **Error Handling**: Flash messaging system for user feedback

### Data Storage Architecture
- **Storage Format**: JSON file-based persistence (school_data.json)
- **Data Manager Pattern**: Centralized data access through DataManager class
- **Entity Structure**: 
  - Professores (Teachers) with many-to-many relationship to disciplines
  - Disciplinas (Subjects/Disciplines) 
  - Turmas (Classes) with weekly class count
  - Alocacoes (Allocations) linking teachers to class-subject combinations
- **ID Management**: Auto-incrementing ID system for each entity type

### Core Features Architecture
- **CRUD Operations**: Complete Create, Read, Update, Delete for all entities
- **Allocation System**: Interactive table-based allocation with teacher filtering by discipline
- **Reporting System**: Dual report types (by class and by teacher) with print functionality
- **Validation Logic**: Form validation with flash messaging for user feedback

### Routing Architecture
- **RESTful Routes**: Organized by entity type with consistent naming patterns
- **Modal Integration**: Frontend modals for add/edit operations
- **AJAX Support**: Ready for future AJAX implementations
- **Print-friendly**: Dedicated print stylesheets for reports

## External Dependencies

### Frontend Dependencies
- **Bootstrap 5**: CSS framework loaded via CDN (bootstrap-agent-dark-theme.min.css)
- **Font Awesome 6.0**: Icon library loaded via CDN
- **Custom CSS**: Local stylesheet (static/style.css) for application-specific styling

### Backend Dependencies
- **Flask**: Core web framework for routing, templating, and request handling
- **Python Standard Library**: 
  - json for data persistence
  - os for file operations and environment variables
  - logging for debug and error tracking
  - typing for type hints

### Development Dependencies
- **Local Development**: Configured for host='0.0.0.0', port=5000 with debug mode
- **Session Secret**: Environment variable support (SESSION_SECRET) with development fallback

### File System Dependencies
- **Data Persistence**: Local JSON file (school_data.json) for data storage
- **Static Assets**: CSS files in static/ directory
- **Templates**: HTML templates in templates/ directory with inheritance structure

### Future Packaging Support
- **Distribution Ready**: Architecture supports packaging with PyInstaller or cx_Freeze
- **Self-contained**: All dependencies manageable for standalone distribution
- **Local Execution**: Designed for local browser-based operation without external services