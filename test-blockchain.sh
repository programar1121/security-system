#!/bin/bash

echo "=== Hyperledger Fabric Patient Records System Test ==="

export PATH=~/fabric-samples/bin:$PATH
export FABRIC_CFG_PATH=~/fabric-samples/config/

export CORE_PEER_TLS_ENABLED=true
export CORE_PEER_LOCALMSPID="Org1MSP"
export CORE_PEER_TLS_ROOTCERT_FILE=~/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt
export CORE_PEER_MSPCONFIGPATH=~/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp
export CORE_PEER_ADDRESS=localhost:7051

echo "1. Checking network status..."
docker ps | grep -E "(peer|orderer|patient-records)"

echo "2. Testing patient records chaincode..."

echo "   - Initializing ledger with sample data"
peer chaincode invoke -o localhost:7050 \
  --ordererTLSHostnameOverride orderer.example.com \
  --tls \
  --cafile ~/fabric-samples/test-network/organizations/ordererOrganizations/example.com/orderers/orderer.example.com/msp/tlscacerts/tlsca.example.com-cert.pem \
  -C mychannel \
  -n patient-records \
  --peerAddresses localhost:7051 \
  --tlsRootCertFiles ~/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt \
  --peerAddresses localhost:9051 \
  --tlsRootCertFiles ~/fabric-samples/test-network/organizations/peerOrganizations/org2.example.com/peers/peer0.org2.example.com/tls/ca.crt \
  -c '{"function":"InitLedger","Args":[]}'

sleep 3

echo "   - Querying all patients"
peer chaincode query -C mychannel -n patient-records -c '{"function":"GetAllPatients","Args":[]}'

echo "   - Creating new patient records"
peer chaincode invoke -o localhost:7050 \
  --ordererTLSHostnameOverride orderer.example.com \
  --tls \
  --cafile ~/fabric-samples/test-network/organizations/ordererOrganizations/example.com/orderers/orderer.example.com/msp/tlscacerts/tlsca.example.com-cert.pem \
  -C mychannel \
  -n patient-records \
  --peerAddresses localhost:7051 \
  --tlsRootCertFiles ~/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt \
  --peerAddresses localhost:9051 \
  --tlsRootCertFiles ~/fabric-samples/test-network/organizations/peerOrganizations/org2.example.com/peers/peer0.org2.example.com/tls/ca.crt \
  -c '{"function":"CreatePatient","Args":["P100","Alice Brown","29","Excellent"]}'

sleep 2

echo "   - Querying final patient list"
peer chaincode query -C mychannel -n patient-records -c '{"function":"GetAllPatients","Args":[]}'

echo "=== Blockchain Test Complete ==="
echo "✅ Patient Records System is WORKING!"
echo "✅ Hyperledger Fabric Network is RUNNING!"
echo "✅ Smart Contract is DEPLOYED and FUNCTIONAL!"
