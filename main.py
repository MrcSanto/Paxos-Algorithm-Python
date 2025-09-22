from typing import Optional
from dataclasses import dataclass


@dataclass
class Proposal:
    """Representa uma proposta no algoritmo Paxos"""

    id: int
    value: str


class Acceptor:
    """Implementa um nó Acceptor no algoritmo Paxos"""

    def __init__(self, name: str):
        self.name = name
        self.promised_id: Optional[int] = None  # Maior ID prometido
        self.accepted_proposal: Optional[Proposal] = None  # Proposta aceita
        self.is_failed = False  # Novo: simula falha do acceptor

    def fail(self):
        """Simula falha do acceptor"""
        self.is_failed = True
        print(f"  {self.name}: FALHOU - não responde mais")

    def recover(self):
        """Recupera o acceptor da falha"""
        self.is_failed = False
        print(f"  {self.name}: RECUPEROU - volta a responder")

    def prepare(self, proposal_id: int) -> dict:
        """
        Fase 1: Prepare - Responde a uma solicitação de preparação
        """
        if self.is_failed:
            print(f"  {self.name}: SEM RESPOSTA (falhou)")
            return {"status": "no_response"}

        print(f"  {self.name}: Recebeu PREPARE com ID {proposal_id}")

        # Se já prometeu um ID maior, rejeita
        if self.promised_id is not None and proposal_id <= self.promised_id:
            print(
                f"  {self.name}: REJEITOU - ID {proposal_id} <= promised_id {self.promised_id}"
            )
            return {
                "status": "rejected",
                "reason": f"ID {proposal_id} <= promised_id {self.promised_id}",
            }

        # Promete não aceitar propostas com ID menor
        self.promised_id = proposal_id

        response = {
            "status": "promised",
            "acceptor": self.name,
            "promised_id": proposal_id,
        }

        # Se já aceitou uma proposta, inclui na resposta
        if self.accepted_proposal:
            response["accepted_proposal"] = self.accepted_proposal
            print(
                f"  {self.name}: PROMETEU ID {proposal_id}, já aceitou {self.accepted_proposal}"
            )
        else:
            print(f"  {self.name}: PROMETEU ID {proposal_id}, nenhuma proposta aceita")

        return response

    def accept(self, proposal: Proposal) -> dict:
        """
        Fase 2: Accept - Aceita ou rejeita uma proposta
        """
        if self.is_failed:
            print(f"  {self.name}: SEM RESPOSTA (falhou)")
            return {"status": "no_response"}

        print(
            f"  {self.name}: Recebeu ACCEPT-REQUEST para ID {proposal.id}, valor '{proposal.value}'"
        )

        # Se prometeu um ID maior, rejeita
        if self.promised_id is not None and proposal.id < self.promised_id:
            print(
                f"  {self.name}: REJEITOU - ID {proposal.id} < promised_id {self.promised_id}"
            )
            return {
                "status": "rejected",
                "reason": f"ID {proposal.id} < promised_id {self.promised_id}",
            }

        # Aceita a proposta
        self.accepted_proposal = proposal
        self.promised_id = proposal.id
        print(
            f"  {self.name}: Retornou ACCEPT proposta ID {proposal.id}, valor '{proposal.value}'"
        )

        return {
            "status": "accepted",
            "acceptor": self.name,
            "accepted_proposal": proposal,
        }

    def reset(self):
        """Reseta o estado do acceptor"""
        self.promised_id = None
        self.accepted_proposal = None
        self.is_failed = False


class Proposer:
    """Implementa um nó Proposer no algoritmo Paxos"""

    def __init__(self, name: str):
        self.name = name
        self.proposal_counter = 0
        self.is_failed = False  # Novo: simula falha do proposer

    def fail(self):
        """Simula falha do proposer"""
        self.is_failed = True
        print(f"\n{self.name}: FALHOU durante a execução!")

    def recover(self):
        """Recupera o proposer da falha"""
        self.is_failed = False
        print(f"{self.name}: RECUPEROU da falha")

    def propose(
        self,
        acceptors: list[Acceptor],
        value: str,
        custom_id: Optional[int] = None,
        fail_after_prepare: bool = False,
    ) -> bool:
        """
        Executa o algoritmo Paxos completo para propor um valor
        fail_after_prepare: simula falha do proposer após a fase prepare
        """
        # Gera ID da proposta
        if custom_id is not None:
            proposal_id = custom_id
        else:
            self.proposal_counter += 1
            proposal_id = self.proposal_counter

        print(f"\n{self.name}: Iniciando proposta ID {proposal_id}, valor '{value}'")

        # FASE 1: PREPARE
        print(f"\n--- FASE 1: PREPARE (ID {proposal_id}) ---")
        prepare_responses = []

        for acceptor in acceptors:
            response = acceptor.prepare(proposal_id)
            prepare_responses.append(response)

        # Verifica se obteve maioria de promessas
        promised_count = sum(1 for r in prepare_responses if r["status"] == "promised")
        majority = len(acceptors) // 2 + 1

        print(
            f"\n{self.name}: Recebeu {promised_count} promessas de {len(acceptors)} acceptors"
        )
        print(f"{self.name}: Maioria necessária: {majority}")

        if promised_count < majority:
            print(f"{self.name}: FALHOU - Não obteve maioria na fase PREPARE")
            return False

        # Simula falha do proposer após fase PREPARE
        if fail_after_prepare:
            self.fail()
            print(f"{self.name}: Não pode continuar para fase ACCEPT")
            return False

        # Verifica se algum acceptor já aceitou uma proposta
        highest_accepted = None
        for response in prepare_responses:
            if response["status"] == "promised" and "accepted_proposal" in response:
                accepted_prop = response["accepted_proposal"]
                if highest_accepted is None or accepted_prop.id > highest_accepted.id:
                    highest_accepted = accepted_prop

        # Decide o valor final da proposta
        if highest_accepted:
            final_value = highest_accepted.value
            print(
                f"\n{self.name}: Deve usar valor já aceito: '{final_value}' (ID {highest_accepted.id})"
            )
        else:
            final_value = value
            print(f"\n{self.name}: Pode usar valor original: '{final_value}'")

        # FASE 2: ACCEPT
        print(f"\n--- FASE 2: ACCEPT (ID {proposal_id}, valor '{final_value}') ---")
        final_proposal = Proposal(proposal_id, final_value)
        accept_responses = []

        # Envia apenas para os acceptors que prometeram
        promising_acceptors = [
            acceptors[i]
            for i, r in enumerate(prepare_responses)
            if r["status"] == "promised"
        ]

        for acceptor in promising_acceptors:
            response = acceptor.accept(final_proposal)
            accept_responses.append(response)

        # Verifica se obteve maioria de aceitações
        accepted_count = sum(1 for r in accept_responses if r["status"] == "accepted")

        print(
            f"\n{self.name}: Recebeu {accepted_count} aceite(s) de {len(promising_acceptors)} acceptors"
        )

        if accepted_count >= majority:
            print(f"{self.name}: SUCESSO - Valor '{final_value}' foi escolhido!")
            return True
        else:
            print(f"{self.name}: FALHOU - Não obteve maioria na fase ACCEPT")
            return False


def print_acceptor_states(acceptors: list[Acceptor]):
    """Mostra o estado atual de todos os acceptors"""
    print("\n=== Estado dos Acceptors ===")
    for acceptor in acceptors:
        status = "(FALHOU)" if acceptor.is_failed else ""
        if acceptor.accepted_proposal:
            print(
                f"{acceptor.name}: promised_id={acceptor.promised_id}, "
                f"accepted=(ID:{acceptor.accepted_proposal.id}, valor:'{acceptor.accepted_proposal.value}') {status}"
            )
        else:
            print(
                f"{acceptor.name}: promised_id={acceptor.promised_id}, accepted=None {status}"
            )


def reset_all_acceptors(acceptors: list[Acceptor]):
    """Reseta todos os acceptors"""
    for acceptor in acceptors:
        acceptor.reset()


def main():
    """Executa os cinco cenários de teste"""
    proposer = Proposer("Proposer 1")
    acceptors = [Acceptor("Acceptor 1"), Acceptor("Acceptor 2"), Acceptor("Acceptor 3")]

    print("\n\nCENÁRIO 1: Caso perfeito")
    print("1 proposer, 3 acceptors, sem conflitos")
    reset_all_acceptors(acceptors)
    proposer.propose(acceptors, "gato", custom_id=5)
    print_acceptor_states(acceptors)

    print("\n\nCENÁRIO 2: ID menor que já prometido")
    print("Proposer tenta usar ID menor - deve ser rejeitado")
    # Não reseta os acceptors para manter o estado anterior
    proposer.propose(acceptors, "cachorro", custom_id=4)
    print_acceptor_states(acceptors)

    print("\n\nCENÁRIO 3: ID maior, mas valor já aceito")
    print("Proposer com ID maior deve usar o valor já aceito")
    # Não reseta para manter o estado com valor aceito
    proposer.propose(acceptors, "cachorro", custom_id=6)  # ID maior
    print_acceptor_states(acceptors)

    # cenarios com falha
    print("\n\nCENÁRIO 4: Falha de um Acceptor")
    print("Um acceptor falha, mas ainda há maioria (2/3)")
    reset_all_acceptors(acceptors)
    # Simula falha do Acceptor 3
    acceptors[2].fail()

    proposer_2 = Proposer("Proposer 2")
    result = proposer_2.propose(acceptors, "pássaro", custom_id=7)
    print(f"\nResultado com 1 acceptor falhado: {'SUCESSO' if result else 'FALHA'}")
    print_acceptor_states(acceptors)

    print("\n\nCENÁRIO 5: Proposer falha após fase PREPARE")
    print("Proposer obtém maioria no PREPARE mas falha antes do ACCEPT")
    reset_all_acceptors(acceptors)

    proposer_3 = Proposer("Proposer 3")
    result = proposer_3.propose(
        acceptors, "peixe", custom_id=8, fail_after_prepare=True
    )
    print(f"\nResultado com proposer falhando: {'SUCESSO' if result else 'FALHA'}")
    print_acceptor_states(acceptors)

    # Demonstra que outro proposer pode completar o consenso
    print("\n--- Novo proposer tenta completar o consenso ---")
    proposer_4 = Proposer("Proposer 4")
    result = proposer_4.propose(acceptors, "peixe", custom_id=9)
    print(f"\nResultado com novo proposer: {'SUCESSO' if result else 'FALHA'}")
    print_acceptor_states(acceptors)


if __name__ == "__main__":
    main()
