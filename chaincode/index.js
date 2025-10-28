/*
 * Copyright IBM Corp. All Rights Reserved.
 *
 * SPDX-License-Identifier: Apache-2.0
 */

'use strict';

const { Contract } = require('fabric-contract-api');

class PatientRecords extends Contract {

    async InitLedger(ctx) {
        console.info('============= START : Initialize Ledger ===========');
        const patients = [
            {
                ID: 'patient1',
                Name: 'John Doe',
                Age: '35',
                Condition: 'Stable',
                EncryptedData: 'aes256_encrypted_medical_data_1', // ADDED
                AccessLogs: [], // ADDED
                Permissions: { // ADDED
                    'doctor1': ['read', 'emergency'],
                    'doctor2': ['read']
                }
            },
            {
                ID: 'patient2', 
                Name: 'Jane Smith',
                Age: '28',
                Condition: 'Recovering',
                EncryptedData: 'aes256_encrypted_medical_data_2', // ADDED
                AccessLogs: [], // ADDED
                Permissions: { // ADDED
                    'doctor1': ['read']
                }
            },
        ];

        for (const patient of patients) {
            patient.docType = 'patient';
            await ctx.stub.putState(patient.ID, Buffer.from(JSON.stringify(patient)));
            console.info(`Added <--> ${patient.Name}`);
        }
        console.info('============= END : Initialize Ledger ===========');
    }

    // ✅ EXISTING FUNCTION - Keep as is
    async CreatePatient(ctx, id, name, age, condition) {
        const exists = await this.PatientExists(ctx, id);
        if (exists) {
            throw new Error(`The patient ${id} already exists`);
        }

        const patient = {
            ID: id,
            Name: name,
            Age: age,
            Condition: condition,
            EncryptedData: '', // ADDED: Will be set when storing medical records
            AccessLogs: [], // ADDED: Track all access attempts
            Permissions: {}, // ADDED: Access control list
            docType: 'patient'
        };
        await ctx.stub.putState(id, Buffer.from(JSON.stringify(patient)));
        return JSON.stringify(patient);
    }

    // ✅ EXISTING FUNCTION - Keep as is  
    async ReadPatient(ctx, id) {
        const patientJSON = await ctx.stub.getState(id);
        if (!patientJSON || patientJSON.length === 0) {
            throw new Error(`The patient ${id} does not exist`);
        }
        return patientJSON.toString();
    }

    // ✅ EXISTING FUNCTION - Keep as is
    async PatientExists(ctx, id) {
        const patientJSON = await ctx.stub.getState(id);
        return patientJSON && patientJSON.length > 0;
    }

    // ✅ EXISTING FUNCTION - Keep as is
    async GetAllPatients(ctx) {
        const allResults = [];
        const iterator = await ctx.stub.getStateByRange('', '');
        let result = await iterator.next();
        while (!result.done) {
            const strValue = Buffer.from(result.value.value.toString()).toString('utf8');
            let record;
            try {
                record = JSON.parse(strValue);
            } catch (err) {
                console.log(err);
                record = strValue;
            }
            allResults.push(record);
            result = await iterator.next();
        }
        return JSON.stringify(allResults);
    }

    // 🆕 DAY 1 ADDITION: Store Encrypted Medical Data
    async StoreMedicalData(ctx, patientId, encryptedData, dataType = 'general') {
        const exists = await this.PatientExists(ctx, patientId);
        if (!exists) {
            throw new Error(`The patient ${patientId} does not exist`);
        }

        const patientJSON = await ctx.stub.getState(patientId);
        const patient = JSON.parse(patientJSON.toString());
        
        // Store encrypted medical data
        patient.EncryptedData = encryptedData;
        patient.LastUpdated = new Date().toISOString();
        patient.DataType = dataType; // 'vitals', 'lab_results', 'imaging', etc.
        
        await ctx.stub.putState(patientId, Buffer.from(JSON.stringify(patient)));
        
        console.info(`✅ Medical data stored for patient: ${patientId}`);
        return JSON.stringify({
            success: true,
            patientId: patientId,
            dataType: dataType,
            timestamp: patient.LastUpdated
        });
    }

    // 🆕 DAY 1 ADDITION: Grant Access to Medical Professional
    async GrantAccess(ctx, patientId, doctorId, permissionLevel = 'read') {
        const exists = await this.PatientExists(ctx, patientId);
        if (!exists) {
            throw new Error(`The patient ${patientId} does not exist`);
        }

        const patientJSON = await ctx.stub.getState(patientId);
        const patient = JSON.parse(patientJSON.toString());
        
        // Initialize permissions if not exists
        if (!patient.Permissions) {
            patient.Permissions = {};
        }
        
        // Grant access
        patient.Permissions[doctorId] = [permissionLevel];
        patient.LastUpdated = new Date().toISOString();
        
        await ctx.stub.putState(patientId, Buffer.from(JSON.stringify(patient)));
        
        console.info(`✅ Access granted: ${doctorId} can ${permissionLevel} records of ${patientId}`);
        return JSON.stringify({
            success: true,
            patientId: patientId,
            doctorId: doctorId,
            permission: permissionLevel,
            grantedAt: patient.LastUpdated
        });
    }

    // 🆕 DAY 1 ADDITION: Secure Patient Data Access with Logging
    async AccessPatientRecord(ctx, patientId, accessorId, purpose = 'treatment') {
        const exists = await this.PatientExists(ctx, patientId);
        if (!exists) {
            throw new Error(`The patient ${patientId} does not exist`);
        }

        const patientJSON = await ctx.stub.getState(patientId);
        const patient = JSON.parse(patientJSON.toString());
        
        // Check permissions
        const hasAccess = await this.CheckAccessPermission(ctx, patientId, accessorId);
        if (!hasAccess) {
            // Log unauthorized access attempt
            await this.LogAccessAttempt(ctx, patientId, accessorId, 'DENIED', purpose);
            throw new Error(`❌ Access denied: ${accessorId} cannot access records of ${patientId}`);
        }

        // Log successful access
        await this.LogAccessAttempt(ctx, patientId, accessorId, 'GRANTED', purpose);
        
        // Return patient data (encrypted - decryption happens client-side)
        return JSON.stringify({
            success: true,
            patient: {
                ID: patient.ID,
                Name: patient.Name,
                Age: patient.Age,
                Condition: patient.Condition,
                EncryptedData: patient.EncryptedData, // Client will decrypt
                DataType: patient.DataType
            },
            accessedBy: accessorId,
            accessedAt: new Date().toISOString(),
            purpose: purpose
        });
    }

    // 🆕 DAY 1 ADDITION: Check Access Permissions
    async CheckAccessPermission(ctx, patientId, accessorId) {
        const patientJSON = await ctx.stub.getState(patientId);
        const patient = JSON.parse(patientJSON.toString());
        
        // Emergency override - doctors can access in emergencies
        if (accessorId.includes('emergency') || accessorId.includes('er_')) {
            return true;
        }

        // Check permissions
        if (patient.Permissions && patient.Permissions[accessorId]) {
            return true;
        }
        
        return false;
    }

    // 🆕 DAY 1 ADDITION: Log All Access Attempts
    async LogAccessAttempt(ctx, patientId, accessorId, status, purpose) {
        const patientJSON = await ctx.stub.getState(patientId);
        const patient = JSON.parse(patientJSON.toString());
        
        // Initialize access logs if not exists
        if (!patient.AccessLogs) {
            patient.AccessLogs = [];
        }
        
        const accessLog = {
            accessorId: accessorId,
            timestamp: new Date().toISOString(),
            status: status, // 'GRANTED' or 'DENIED'
            purpose: purpose,
            txId: ctx.stub.getTxID()
        };
        
        patient.AccessLogs.push(accessLog);
        patient.LastUpdated = new Date().toISOString();
        
        await ctx.stub.putState(patientId, Buffer.from(JSON.stringify(patient)));
        
        console.info(`📝 Access logged: ${accessorId} ${status} access to ${patientId}`);
        return JSON.stringify(accessLog);
    }

    // 🆕 DAY 1 ADDITION: Get Access Logs for Auditing
    async GetAccessLogs(ctx, patientId) {
        const exists = await this.PatientExists(ctx, patientId);
        if (!exists) {
            throw new Error(`The patient ${patientId} does not exist`);
        }

        const patientJSON = await ctx.stub.getState(patientId);
        const patient = JSON.parse(patientJSON.toString());
        
        return JSON.stringify({
            patientId: patientId,
            accessLogs: patient.AccessLogs || [],
            totalAccesses: (patient.AccessLogs || []).length
        });
    }

    // 🆕 DAY 1 ADDITION: Revoke Access
    async RevokeAccess(ctx, patientId, doctorId) {
        const exists = await this.PatientExists(ctx, patientId);
        if (!exists) {
            throw new Error(`The patient ${patientId} does not exist`);
        }

        const patientJSON = await ctx.stub.getState(patientId);
        const patient = JSON.parse(patientJSON.toString());
        
        if (patient.Permissions && patient.Permissions[doctorId]) {
            delete patient.Permissions[doctorId];
            patient.LastUpdated = new Date().toISOString();
            
            await ctx.stub.putState(patientId, Buffer.from(JSON.stringify(patient)));
            
            console.info(`✅ Access revoked: ${doctorId} can no longer access ${patientId}`);
            return JSON.stringify({
                success: true,
                patientId: patientId,
                doctorId: doctorId,
                action: 'revoked',
                timestamp: patient.LastUpdated
            });
        } else {
            throw new Error(`No access found to revoke for ${doctorId} on ${patientId}`);
        }
    }
}

module.exports = PatientRecords;