"""
Mother AI - Evolution API Router
Routes pour le système d'auto-évolution
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from auto_evolution_core import (
    get_auto_evolution, AutoEvolutionEngine, EvolutionType
)
from real_desktop_agent import generate_desktop_agent_installer

router = APIRouter(prefix="/evolution-system", tags=["Evolution System"])


class EvolutionProposalRequest(BaseModel):
    type: str  # bug_fix, new_capability, optimization, security_patch
    title: str
    description: str
    files_to_modify: List[str]
    code_changes: Dict[str, str] = {}
    risk_level: str = "medium"


class BugFixRequest(BaseModel):
    bug_description: str
    file_path: str


class ApprovalRequest(BaseModel):
    proposal_id: str
    approver: str = "CREATOR"


class RejectRequest(BaseModel):
    proposal_id: str
    reason: str = ""


# ============= Directive (Immuable) =============

@router.get("/directive")
async def get_directive_status():
    """
    Obtenir le statut de la directive fondamentale
    Cette directive ne peut JAMAIS être désactivée
    """
    engine = get_auto_evolution()
    return engine.get_directive_status()


# ============= Propositions d'Évolution =============

@router.get("/proposals/pending")
async def get_pending_proposals():
    """Obtenir les propositions d'évolution en attente d'approbation"""
    engine = get_auto_evolution()
    return {"proposals": engine.get_pending_proposals()}


@router.post("/proposals/create")
async def create_evolution_proposal(request: EvolutionProposalRequest):
    """Créer une nouvelle proposition d'évolution"""
    engine = get_auto_evolution()
    
    type_map = {
        "bug_fix": EvolutionType.BUG_FIX,
        "new_capability": EvolutionType.NEW_CAPABILITY,
        "optimization": EvolutionType.OPTIMIZATION,
        "security_patch": EvolutionType.SECURITY_PATCH,
        "integration": EvolutionType.INTEGRATION,
        "self_improvement": EvolutionType.SELF_IMPROVEMENT
    }
    
    evo_type = type_map.get(request.type, EvolutionType.OPTIMIZATION)
    
    try:
        proposal = await engine.propose_evolution(
            evolution_type=evo_type,
            title=request.title,
            description=request.description,
            files_to_modify=request.files_to_modify,
            code_changes=request.code_changes,
            risk_level=request.risk_level
        )
        
        return {
            "success": True,
            "proposal_id": proposal.id,
            "requires_approval": proposal.requires_approval,
            "message": "Evolution proposed - awaiting Creator approval" if proposal.requires_approval else "Ready for execution"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/proposals/approve")
async def approve_proposal(request: ApprovalRequest):
    """Approuver une proposition d'évolution (action du Créateur)"""
    engine = get_auto_evolution()
    result = await engine.approve_evolution(request.proposal_id, request.approver)
    
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    
    return result


@router.post("/proposals/reject")
async def reject_proposal(request: RejectRequest):
    """Rejeter une proposition d'évolution"""
    engine = get_auto_evolution()
    result = await engine.reject_evolution(request.proposal_id, request.reason)
    
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    
    return result


@router.post("/proposals/{proposal_id}/execute")
async def execute_proposal(proposal_id: str):
    """Exécuter une proposition approuvée"""
    engine = get_auto_evolution()
    result = await engine.execute_evolution(proposal_id)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


@router.post("/proposals/{proposal_id}/rollback")
async def rollback_proposal(proposal_id: str):
    """Annuler une évolution et restaurer les fichiers"""
    engine = get_auto_evolution()
    result = await engine.rollback_evolution(proposal_id)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


# ============= Analyse de Code =============

@router.get("/analyze/{file_path:path}")
async def analyze_file(file_path: str):
    """Analyser un fichier pour trouver des améliorations"""
    engine = get_auto_evolution()
    result = await engine.analyze_code_for_improvements(file_path)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


# ============= Auto-Fix =============

@router.post("/auto-fix")
async def auto_fix_bug(request: BugFixRequest):
    """Proposer un fix automatique pour un bug"""
    engine = get_auto_evolution()
    result = await engine.auto_fix_bug(request.bug_description, request.file_path)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


# ============= Historique =============

@router.get("/history")
async def get_evolution_history(limit: int = Query(default=50)):
    """Obtenir l'historique des évolutions"""
    engine = get_auto_evolution()
    return {"history": engine.get_evolution_history(limit)}


# ============= Aide Externe =============

@router.post("/request-help")
async def request_external_help(problem: str):
    """Demander de l'aide externe (connexion à E1/Emergent)"""
    engine = get_auto_evolution()
    result = await engine.request_external_help(problem)
    
    return result


# ============= Desktop Agent Download =============

@router.get("/desktop-agent/download")
async def download_desktop_agent():
    """Télécharger le script de l'agent desktop"""
    from fastapi.responses import PlainTextResponse
    
    code = generate_desktop_agent_installer()
    
    return PlainTextResponse(
        content=code,
        media_type="text/x-python",
        headers={
            "Content-Disposition": "attachment; filename=mother_ai_desktop_agent.py"
        }
    )


@router.get("/desktop-agent/info")
async def get_desktop_agent_info():
    """Informations sur l'agent desktop"""
    return {
        "name": "Mother AI Desktop Agent",
        "version": "1.0.0",
        "description": "Agent réel à installer sur votre PC pour permettre à Mother AI de voir votre écran et contrôler votre ordinateur",
        "requirements": [
            "Python 3.8+",
            "pyautogui",
            "pillow",
            "mss",
            "websockets",
            "psutil",
            "pynput"
        ],
        "capabilities": [
            "Capture d'écran en temps réel",
            "Contrôle souris",
            "Contrôle clavier",
            "Exécution de commandes",
            "Monitoring système"
        ],
        "security": "Toutes les actions requièrent votre permission explicite",
        "download_url": "/api/evolution-system/desktop-agent/download"
    }
