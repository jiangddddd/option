"""Alerts router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=list[schemas.AlertOut])
def get_alerts(db: Session = Depends(get_db)):
    alerts = db.query(models.Alert).filter(models.Alert.user_id == 1).all()
    return alerts


@router.post("", response_model=schemas.AlertOut)
def create_alert(alert: schemas.AlertCreate, db: Session = Depends(get_db)):
    db_alert = models.Alert(
        user_id=1,
        alert_type=alert.alert_type,
        symbol=alert.symbol.upper() if alert.symbol else None,
        condition_operator=alert.condition_operator,
        condition_value=alert.condition_value,
        is_active=alert.is_active,
    )
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert


@router.put("/{alert_id}", response_model=schemas.AlertOut)
def update_alert(alert_id: int, alert: schemas.AlertCreate, db: Session = Depends(get_db)):
    db_alert = db.query(models.Alert).filter(models.Alert.id == alert_id, models.Alert.user_id == 1).first()
    if not db_alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    db_alert.alert_type = alert.alert_type
    db_alert.symbol = alert.symbol.upper() if alert.symbol else None
    db_alert.condition_operator = alert.condition_operator
    db_alert.condition_value = alert.condition_value
    db_alert.is_active = alert.is_active
    db.commit()
    db.refresh(db_alert)
    return db_alert


@router.delete("/{alert_id}")
def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    db_alert = db.query(models.Alert).filter(models.Alert.id == alert_id, models.Alert.user_id == 1).first()
    if not db_alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    db.delete(db_alert)
    db.commit()
    return {"message": "Deleted"}
