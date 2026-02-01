# Project Structure

## Current Organization
```
.
├── .kiro/
│   └── steering/     # AI assistant guidance files
└── (project files to be added)
```

## Recommended Structure Patterns

### General Guidelines
- Keep root directory clean with only essential files
- Use descriptive folder names
- Separate source code from configuration and documentation
- Group related functionality together

### Common Patterns by Project Type

#### Web Applications
```
src/                  # Source code
├── components/       # Reusable components
├── pages/           # Page components
├── utils/           # Utility functions
├── styles/          # Styling files
└── assets/          # Static assets
public/              # Public assets
tests/               # Test files
docs/                # Documentation
```

#### Backend Services
```
src/                 # Source code
├── controllers/     # Request handlers
├── models/          # Data models
├── services/        # Business logic
├── middleware/      # Middleware functions
├── routes/          # Route definitions
└── utils/           # Utility functions
config/              # Configuration files
tests/               # Test files
```

#### Libraries/Packages
```
src/                 # Source code
├── lib/             # Main library code
└── types/           # Type definitions
examples/            # Usage examples
tests/               # Test files
docs/                # Documentation
```

## File Naming Conventions
- Use kebab-case for files and folders
- Use descriptive names that indicate purpose
- Keep names concise but clear
- Use consistent extensions (.js, .ts, .py, etc.)