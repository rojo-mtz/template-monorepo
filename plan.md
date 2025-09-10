# Upload Balance Dialog Implementation Plan

## 1. **Basic Dialog Structure**
- Create dialog component using shadcn/ui Dialog components
- Add trigger button and dialog content with title "Subir nueva balanza"
- Implement proper dialog state management (open/close)

## 2. **Form Schema & Validation**  
- Define form schema using zod (if available) or basic validation
- Handle "name" field (clarify if this should be added to backend or derived from filename)
- File upload validation (file type, size limits)

## 3. **Form Fields Implementation**
- Name input field using shadcn/ui Form components
- File upload input with proper styling and file selection feedback
- Form error handling and validation messages

## 4. **File Upload Flow Integration**
- Use existing `useCreateFileUpload` hook to get presigned URL
- Implement direct file upload to presigned URL
- Add upload progress indicator using Progress component
- Handle upload completion and status updates

## 5. **Trial Balance Creation**
- Create hook for trial balance creation API call
- Connect file upload completion to trial balance creation
- Use upload_token from file upload response

## 6. **Loading States & Error Handling**
- Add loading spinners for each step of the process
- Implement comprehensive error handling with user-friendly messages
- Add success feedback and dialog closure

## 7. **Integration & Polish**
- Ensure proper form reset after successful submission
- Add proper TypeScript types for all data structures
- Test complete flow and handle edge cases

**Note:** Need to clarify if a separate "name" field should be added to the backend TrialBalance model or if we should use the uploaded filename as the name.