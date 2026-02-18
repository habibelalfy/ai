FROM node:18-alpine

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy application code
COPY . .

# Build the React app
RUN npm run build

# Expose port
EXPOSE 3000

# Use nginx to serve the built app
CMD ["npm", "start"]