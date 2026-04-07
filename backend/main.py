from fastapi import FastAPI, Depends, UploadFile, File
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from .db.database import SessionLocal, engine
from .db import models
from .services.extraction import extract_guardrails_from_pdf
from .services.validation import (
    validate_guardrail_item,
    detect_duplicate_guardrails,
    sanitize_guardrail_data,
    GuardrailImportError,
)
from datetime import datetime
import tempfile
import os
import json

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="PolicyRail API")

class GuardrailCreate(BaseModel):
    name: str
    intent: str
    originating_policy_document: str
    definition: str
    business_rules: str
    category: str
    enforcement_level: str
    scope: str

class GuardrailUpdate(BaseModel):
    name: str
    intent: str
    originating_policy_document: str
    definition: str
    business_rules: str
    category: str
    enforcement_level: str
    scope: str

class ImportValidationResponse(BaseModel):
    valid_items: list
    invalid_items: list
    conflicts: list
    total_items: int

class ConflictResolutionItem(BaseModel):
    index: int
    decision: str  # "skip" or "update"

class ImportWithResolutionRequest(BaseModel):
    items: list
    resolution_decisions: list = []  # List of ConflictResolutionItem

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/guardrails")
def read_guardrails(db: Session = Depends(get_db)):
    return db.query(models.Guardrail).all()

@app.post("/api/guardrails")
def create_guardrail(guardrail: GuardrailCreate, db: Session = Depends(get_db)):
    db_guardrail = models.Guardrail(**guardrail.model_dump())
    db.add(db_guardrail)
    db.commit()
    db.refresh(db_guardrail)
    return db_guardrail

@app.put("/api/guardrails/{guardrail_id}")
def update_guardrail(guardrail_id: int, guardrail: GuardrailUpdate, db: Session = Depends(get_db)):
    db_guardrail = db.query(models.Guardrail).filter(models.Guardrail.id == guardrail_id).first()
    if not db_guardrail:
        return JSONResponse(status_code=404, content={"message": "Guardrail not found"})
    db_guardrail.name = guardrail.name
    db_guardrail.intent = guardrail.intent
    db_guardrail.originating_policy_document = guardrail.originating_policy_document
    db_guardrail.definition = guardrail.definition
    db_guardrail.business_rules = guardrail.business_rules
    db_guardrail.category = guardrail.category
    db_guardrail.enforcement_level = guardrail.enforcement_level
    db_guardrail.scope = guardrail.scope
    db.commit()
    db.refresh(db_guardrail)
    return db_guardrail

@app.delete("/api/guardrails/{guardrail_id}")
def delete_guardrail(guardrail_id: int, db: Session = Depends(get_db)):
    db_guardrail = db.query(models.Guardrail).filter(models.Guardrail.id == guardrail_id).first()
    if not db_guardrail:
        return JSONResponse(status_code=404, content={"message": "Guardrail not found"})
    db.delete(db_guardrail)
    db.commit()
    return {"ok": True}

@app.delete("/api/guardrails")
def delete_all_guardrails(db: Session = Depends(get_db)):
    db.query(models.Guardrail).delete()
    db.commit()
    return {"ok": True}

@app.post("/api/upload")
def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".pdf"):
        return JSONResponse(status_code=400, content={"message": "Must be a PDF file."})

    fd, tmp_path = tempfile.mkstemp(suffix=".pdf")
    try:
        content = file.file.read()
        with os.fdopen(fd, 'wb') as f:
            f.write(content)
        guardrails = extract_guardrails_from_pdf(tmp_path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    # Store guardrails in DB
    created = []
    for g in guardrails:
        g["originating_policy_document"] = file.filename
        db_guardrail = models.Guardrail(**g)
        db.add(db_guardrail)
        db.commit()
        db.refresh(db_guardrail)
        created.append(db_guardrail)
        
    return {"message": "Extracted", "guardrails_created": len(created)}

@app.get("/api/guardrails/{guardrail_id}/export")
def export_single_guardrail(guardrail_id: int, db: Session = Depends(get_db)):
    """Export a single guardrail as JSON."""
    db_guardrail = db.query(models.Guardrail).filter(models.Guardrail.id == guardrail_id).first()
    if not db_guardrail:
        return JSONResponse(status_code=404, content={"message": "Guardrail not found"})
    
    # Dump to dict without id
    data = {
        "name": db_guardrail.name,
        "intent": db_guardrail.intent,
        "originating_policy_document": db_guardrail.originating_policy_document,
        "definition": db_guardrail.definition,
        "business_rules": db_guardrail.business_rules,
        "category": db_guardrail.category,
        "enforcement_level": db_guardrail.enforcement_level,
        "scope": db_guardrail.scope,
    }
    return JSONResponse(
        content=data,
        headers={"Content-Disposition": f"attachment; filename=guardrail_{db_guardrail.name.replace(' ', '_')}.json"}
    )

@app.get("/api/guardrails/export")
def export_all_guardrails(db: Session = Depends(get_db)):
    """Export all guardrails as JSON with metadata."""
    guardrails = db.query(models.Guardrail).all()
    data = {
        "export_timestamp": datetime.utcnow().isoformat(),
        "total_count": len(guardrails),
        "guardrails": [
            {
                "name": g.name,
                "intent": g.intent,
                "originating_policy_document": g.originating_policy_document,
                "definition": g.definition,
                "business_rules": g.business_rules,
                "category": g.category,
                "enforcement_level": g.enforcement_level,
                "scope": g.scope,
            }
            for g in guardrails
        ]
    }
    return JSONResponse(
        content=data,
        headers={"Content-Disposition": f"attachment; filename=guardrails_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"}
    )

@app.post("/api/guardrails/import/validate")
async def validate_import(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Validate guardrails from JSON file before import.
    Returns validation errors, conflicts, and valid items.
    """
    if not file.filename.endswith(".json"):
        return JSONResponse(
            status_code=400,
            content={"message": "Must be a JSON file."}
        )
    
    content = await file.read()
    try:
        data = json.loads(content)
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"message": f"Invalid JSON format: {str(e)}"}
        )
    
    # Handle single object or list
    if isinstance(data, dict):
        # Check if it's a bulk export with metadata
        if "guardrails" in data and isinstance(data["guardrails"], list):
            items = data["guardrails"]
        else:
            items = [data]
    elif isinstance(data, list):
        items = data
    else:
        return JSONResponse(
            status_code=400,
            content={"message": "JSON must be an object or array of objects"}
        )
    
    # Validate each item and detect duplicates
    valid_items = []
    invalid_items = []
    
    for index, item in enumerate(items):
        is_valid, errors = validate_guardrail_item(item, index, GuardrailCreate)
        if is_valid:
            sanitized = sanitize_guardrail_data(item)
            valid_items.append({"index": index, "item": sanitized})
        else:
            invalid_items.append({"index": index, "item": item, "errors": errors})
    
    # Detect conflicts (duplicates)
    conflicts = []
    if valid_items:
        existing = db.query(models.Guardrail).all()
        valid_for_conflict_check = [item["item"] for item in valid_items]
        conflict_objects = detect_duplicate_guardrails(valid_for_conflict_check, existing)
        conflicts = [c.to_dict() for c in conflict_objects]
    
    return {
        "total_items": len(items),
        "valid_count": len(valid_items),
        "invalid_count": len(invalid_items),
        "conflict_count": len(conflicts),
        "valid_items": valid_items,
        "invalid_items": invalid_items,
        "conflicts": conflicts
    }

@app.post("/api/guardrails/import")
async def import_guardrails(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Import guardrails from JSON file.
    Handles duplicates by creating new entries.
    """
    if not file.filename.endswith(".json"):
        return JSONResponse(
            status_code=400,
            content={"message": "Must be a JSON file."}
        )
    
    content = await file.read()
    try:
        data = json.loads(content)
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"message": f"Invalid JSON format: {str(e)}"}
        )
    
    # Handle single object or list, or bulk export
    if isinstance(data, dict):
        if "guardrails" in data and isinstance(data["guardrails"], list):
            items = data["guardrails"]
        else:
            items = [data]
    elif isinstance(data, list):
        items = data
    else:
        return JSONResponse(
            status_code=400,
            content={"message": "JSON must be an object or array of objects"}
        )
    
    # Validate and import
    created = []
    skipped = []
    errors = []
    
    for index, item in enumerate(items):
        try:
            is_valid, validation_errors = validate_guardrail_item(item, index, GuardrailCreate)
            if not is_valid:
                errors.append({"index": index, "item": item, "errors": validation_errors})
                continue
            
            sanitized = sanitize_guardrail_data(item)
            validated = GuardrailCreate(**sanitized)
            db_guardrail = models.Guardrail(**validated.model_dump())
            db.add(db_guardrail)
            db.commit()
            db.refresh(db_guardrail)
            created.append(db_guardrail)
        except Exception as e:
            errors.append({"index": index, "item": item, "errors": [str(e)]})
    
    return {
        "message": "Import completed",
        "created_count": len(created),
        "error_count": len(errors),
        "created": [
            {
                "id": g.id,
                "name": g.name,
                "category": g.category,
            }
            for g in created
        ],
        "errors": errors
    }

@app.post("/api/guardrails/import/with-resolution")
async def import_with_conflict_resolution(
    request: ImportWithResolutionRequest,
    db: Session = Depends(get_db)
):
    """
    Import guardrails with conflict resolution.
    Allows user to decide whether to skip or update duplicate guardrails.
    """
    items = request.items
    resolution_map = {d.index: d.decision for d in request.resolution_decisions}
    
    created = []
    updated = []
    skipped = []
    errors = []
    
    for index, item in enumerate(items):
        try:
            is_valid, validation_errors = validate_guardrail_item(item, index, GuardrailCreate)
            if not is_valid:
                errors.append({"index": index, "errors": validation_errors})
                continue
            
            sanitized = sanitize_guardrail_data(item)
            
            # Check for duplicate
            existing = db.query(models.Guardrail).filter(
                models.Guardrail.name == sanitized["name"]
            ).first()
            
            if existing:
                decision = resolution_map.get(index, "skip")
                if decision == "update":
                    # Update existing guardrail
                    existing.intent = sanitized["intent"]
                    existing.originating_policy_document = sanitized["originating_policy_document"]
                    existing.definition = sanitized["definition"]
                    existing.business_rules = sanitized["business_rules"]
                    existing.category = sanitized["category"]
                    existing.enforcement_level = sanitized["enforcement_level"]
                    existing.scope = sanitized["scope"]
                    db.commit()
                    updated.append({"id": existing.id, "name": existing.name})
                else:
                    # Skip this item
                    skipped.append({"index": index, "name": sanitized["name"]})
            else:
                # Create new guardrail
                validated = GuardrailCreate(**sanitized)
                db_guardrail = models.Guardrail(**validated.model_dump())
                db.add(db_guardrail)
                db.commit()
                db.refresh(db_guardrail)
                created.append({"id": db_guardrail.id, "name": db_guardrail.name})
        except Exception as e:
            errors.append({"index": index, "errors": [str(e)]})
    
    return {
        "message": "Import with resolution completed",
        "created_count": len(created),
        "updated_count": len(updated),
        "skipped_count": len(skipped),
        "error_count": len(errors),
        "created": created,
        "updated": updated,
        "skipped": skipped,
        "errors": errors
    }

# Mount frontend at root - MUST be last to not interfere with API routes
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
