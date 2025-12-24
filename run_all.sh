#!/bin/bash

echo "Starting all services..."

# Terminal 1: Database
gnome-terminal -- bash -c "docker run --name opportunity_db -e POSTGRES_PASSWORD=password -e POSTGRES_DB=scraper_db -p 5432:5432 postgres:latest; exec bash"

# Terminal 2: Scrapyd
gnome-terminal -- bash -c "cd /home/mac/opportunity_scraper && scrapyd; exec bash"

# Terminal 3: Deploy
sleep 3
gnome-terminal -- bash -c "cd /home/mac/opportunity_scraper && scrapyd-deploy default -p scraper && bash"

# Terminal 4: FastAPI
gnome-terminal -- bash -c "cd /home/mac/opportunity_scraper && uvicorn main:app --host 0.0.0.0 --port 8000 --reload; exec bash"

echo "All services started!"
