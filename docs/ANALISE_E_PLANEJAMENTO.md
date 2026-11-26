# Análise e planejamento

## Síntese da proposta

A proposta original identifica falta de organização em registros físicos de entrada e saída da portaria. O sistema centraliza movimentos, consultas e históricos em uma base única.

## Problema

Anotações em papel ou planilhas podem ficar incompletas, ilegíveis ou descentralizadas, prejudicando a conferência e o histórico.

## Público-alvo

- Porteiros responsáveis pelo atendimento.
- Visitantes.
- Prestadores de serviços.
- Fornecedores.
- Responsáveis.
- Representantes.
- Gestão da instituição, para consulta dos registros.

## Objetivo geral

Criar um sistema local e simples para controlar entradas e saídas de veículos mediante autorizações vinculadas a pessoas e veículos.

## Objetivos específicos

- Identificar o porteiro responsável pela operação.
- Classificar adequadamente os perfis de entrada.
- Cadastrar veículos e seus responsáveis.
- Criar autorizações com período de validade.
- Registrar entradas e saídas.
- Consultar históricos e impedir movimentações com autorização inválida.

## Regras de negócio

1. Toda autorização deve possuir pessoa e veículo obrigatórios.
2. Uma autorização só permite movimentação quando está ativa e dentro do período.
3. Uma pessoa pode possuir vários veículos.
4. Cada veículo pode estar relacionado a várias autorizações.
5. Cada movimentação identifica o porteiro que a registrou.
6. O período final não pode ser anterior ao período inicial.
7. A revogação encerra o uso da autorização.

## Relacionamento das classes

| Classe | Responsabilidade |
|---|---|
| CategoriaPessoa | Classifica os tipos de entrada |
| Pessoa | Guarda dados do indivíduo autorizado |
| Veiculo | Identifica o veículo utilizado |
| Porteiro | Autentica e registra operações |
| Autorizacao | Valida pessoa, veículo, destino e período |
| Movimentacao | Registra entrada ou saída |
