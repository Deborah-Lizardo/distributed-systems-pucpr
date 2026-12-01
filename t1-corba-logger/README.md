# Logger em CORBA

Um serviço de log remoto feito com **CORBA** (TAO, o ACE ORB, em C++). O cliente envia registros
de log para o serviço e depois pode perguntar de onde veio o último registro de uma severidade.

Trabalho em dupla com Ana Júlia Caetano Bento (T1 da disciplina).

**Minha parte:** a implementação do servant (`log`, `locate`, `severidadeParaString`). Os programas servidor e cliente foram feitos pela minha dupla e não estão neste repositório.

## A interface

Definida em [`idl/Logger.idl`](idl/Logger.idl):

- `enum Severidade { DEBUG, WARNING, ERROR, CRITICAL }`
- `oneway void log(severidade, endereco, pid, hora, msg)`: registra uma entrada. É **oneway**, então o cliente não espera resposta do servidor.
- `string locate(Severidade s)`: devolve o **último endereço** que registrou com a severidade `s`, ou lança a exceção de usuário `SeveridadeNaoEncontrada` se ainda não houve nenhum.

## A implementação

[`idl/LoggerI.cpp`](idl/LoggerI.cpp) é o servant (`Logger_i`), feito a partir do esqueleto gerado pelo compilador IDL do TAO:

- `log` imprime o registro (severidade em texto, endereço, pid, hora, mensagem) e guarda o endereço em um `std::map<Severidade, std::string>`, mantendo só o endereço mais recente de cada severidade.
- `locate` procura a severidade nesse map e lança `SeveridadeNaoEncontrada` quando ela não está lá.
- `severidadeParaString` transforma o enum em texto legível.

## O que tem nesta pasta

Só a minha parte do trabalho: a interface (`idl/Logger.idl`) e o servant (`idl/LoggerI.cpp`).
O cabeçalho do servant, os programas servidor e cliente e os arquivos de build não estão aqui, então
esta pasta **não** é um projeto completo que compila sozinho.

## Como compilar

Gere os stubs e skeletons com o compilador IDL do TAO (`tao_idl Logger.idl`) e faça o link
com TAO/ACE.
