.PHONY: dev-backend dev-frontend install-backend install-frontend clean

# Install dependencies
install-backend:
	cd orchestrator && pip install -r requirements.txt

install-frontend:
	cd demo-ui && npm install

# Development servers
dev-backend:
	cd orchestrator && uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd demo-ui && npm run dev

# Build
build-frontend:
	cd demo-ui && npm run build

# Clean
clean:
	rm -rf workspace/*/backend
	rm -rf workspace/*/frontend
	rm -rf workspace/*/report.md
	rm -rf workspace/*/state.json
