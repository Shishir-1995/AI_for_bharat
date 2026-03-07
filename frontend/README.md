# Clinical Documentation Assistant - Frontend

React-based frontend for the AI-powered Clinical Documentation Assistant.

## Features

- 🏥 Clinical note processing with AI summarization
- 🔍 Medical terminology extraction (ICD-10, SNOMED CT)
- 📚 Patient education material generation
- 🔒 Privacy validation and identifier detection
- ✅ Human-in-the-loop approval workflow
- 📊 Audit logging and compliance tracking
- ☁️ AWS Amplify authentication
- 🎨 Tailwind CSS styling

## Tech Stack

- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: Zustand + React Query
- **Routing**: React Router v6
- **Authentication**: AWS Amplify + Cognito
- **API Client**: Axios
- **Icons**: Lucide React

## Prerequisites

- Node.js 18+ and npm
- AWS Account with Cognito configured
- Backend API running (see `/app` directory)

## Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Edit .env with your AWS credentials
nano .env
```

## Environment Variables

Create a `.env` file with:

```env
# API Configuration
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000

# AWS Configuration
VITE_AWS_REGION=us-east-1
VITE_AWS_USER_POOL_ID=your_user_pool_id
VITE_AWS_USER_POOL_CLIENT_ID=your_client_id
VITE_AWS_IDENTITY_POOL_ID=your_identity_pool_id

# AWS Bedrock
VITE_BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0

# Feature Flags
VITE_ENABLE_PRIVACY_VALIDATION=true
VITE_ENABLE_AUDIT_LOG=true

# Environment
VITE_ENVIRONMENT=development
```

## Development

```bash
# Start development server
npm run dev

# Open browser to http://localhost:3000
```

## Build for Production

```bash
# Build optimized production bundle
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   └── Layout.tsx       # Main layout with header/nav
│   ├── pages/               # Page components
│   │   ├── Dashboard.tsx    # Landing page
│   │   ├── ProcessNote.tsx  # Note processing
│   │   ├── Results.tsx      # Results display
│   │   ├── PatientEducation.tsx
│   │   └── AuditLog.tsx
│   ├── services/            # API services
│   │   └── api.ts           # API client
│   ├── App.tsx              # Root component
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── public/                  # Static assets
├── .env.example             # Environment template
├── package.json
├── vite.config.ts
├── tailwind.config.js
└── tsconfig.json
```

## Key Components

### Layout
Main application layout with header, navigation, and footer.

### Dashboard
Landing page with feature cards and recent activity.

### ProcessNote
Clinical note input with privacy validation and processing options.

### Results
Display processing results with tabs for summary and terminology.

### PatientEducation
Generate patient-friendly education materials.

### AuditLog
View compliance audit trail.

## API Integration

The frontend communicates with the FastAPI backend:

```typescript
// Example API call
import { processNote } from './services/api'

const result = await processNote({
  clinical_note: noteText,
  user_id: currentUser.id,
  include_summary: true,
  include_terminology: true,
  include_education: false
})
```

## AWS Amplify Setup

1. **Create Cognito User Pool**:
```bash
aws cognito-idp create-user-pool \
  --pool-name clinical-doc-users \
  --auto-verified-attributes email
```

2. **Create User Pool Client**:
```bash
aws cognito-idp create-user-pool-client \
  --user-pool-id <pool-id> \
  --client-name clinical-doc-web
```

3. **Update .env** with pool IDs

## Deployment

### Option 1: AWS Amplify (Recommended)

```bash
# Install Amplify CLI
npm install -g @aws-amplify/cli

# Initialize Amplify
amplify init

# Add hosting
amplify add hosting

# Deploy
amplify publish
```

### Option 2: S3 + CloudFront

```bash
# Build
npm run build

# Upload to S3
aws s3 sync dist/ s3://your-bucket-name

# Invalidate CloudFront cache
aws cloudfront create-invalidation \
  --distribution-id YOUR_DIST_ID \
  --paths "/*"
```

### Option 3: Docker

```dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Testing

```bash
# Run tests (when implemented)
npm test

# Run linter
npm run lint
```

## Performance Optimization

- Code splitting with React.lazy()
- Image optimization
- Tailwind CSS purging
- Vite build optimization
- CloudFront CDN caching

## Security

- AWS Cognito authentication
- HTTPS only in production
- Content Security Policy headers
- XSS protection
- CSRF tokens

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Contributing

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Submit pull request

## License

MIT

## Support

For issues or questions:
- GitHub Issues
- Email: support@example.com
- Documentation: /docs
